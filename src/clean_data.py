
from pathlib import Path
import json
import pandas as pd


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "source"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
AUDIT_DIR = PROJECT_ROOT / "reports" / "audit"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
AUDIT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD RAW DATA
# --------------------------------------------------

def load_raw_data():
    orders = pd.read_csv(RAW_DIR / "orders.csv")
    customers = pd.read_csv(RAW_DIR / "customers.csv")
    stores = pd.read_csv(RAW_DIR / "stores.csv")
    riders = pd.read_csv(RAW_DIR / "riders.csv")
    experiment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
    rider_cost = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

    with open(RAW_DIR / "cost_sheet.json", "r", encoding="utf-8") as file:
        cost_sheet = json.load(file)

    return (
        orders,
        customers,
        stores,
        riders,
        experiment,
        rider_cost,
        cost_sheet
    )


# --------------------------------------------------
# STANDARDISE CITY NAMES
# --------------------------------------------------

CITY_MAP = {
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}


def clean_city(series):
    cleaned = series.astype("string").str.strip().str.lower()
    return cleaned.map(CITY_MAP).fillna(
        series.astype("string").str.strip().str.title()
    )


# --------------------------------------------------
# STANDARDISE TIMESTAMPS
# app timestamps are naive IST
# legacy_pos timestamps ending in Z are UTC
# --------------------------------------------------

def convert_to_ist(row):
    timestamp = pd.Timestamp(row["created_at"])

    if row["source_system"] == "legacy_pos":
        if timestamp.tzinfo is None:
            timestamp = timestamp.tz_localize("UTC")
        else:
            timestamp = timestamp.tz_convert("UTC")

        return timestamp.tz_convert("Asia/Kolkata")

    # App timestamps are already IST
    if timestamp.tzinfo is None:
        return timestamp.tz_localize("Asia/Kolkata")

    return timestamp.tz_convert("Asia/Kolkata")


# --------------------------------------------------
# CLEAN AND AUDIT ORDERS
# --------------------------------------------------

def clean_orders(orders):

    raw = orders.copy()

    # Preserve original timestamp
    raw["created_at_raw"] = raw["created_at"]

    # Standardise city
    raw["city"] = clean_city(raw["city"])

    # Convert timestamps
    raw["created_at_ist"] = raw.apply(convert_to_ist, axis=1)

    # Count raw UTC-stamped rows before deduplication
    utc_rows = raw["created_at_raw"].astype(str).str.endswith("Z").sum()

    # Exact duplicates in original raw data
    exact_duplicate_rows = int(raw.duplicated().sum())

    # Sort app records before legacy records when equivalent
    raw["source_priority"] = raw["source_system"].map({
        "app": 0,
        "legacy_pos": 1
    }).fillna(2)

    raw = raw.sort_values(
        ["order_id", "source_priority"]
    ).reset_index(drop=True)

    # Fields used to compare duplicate order records
    compare_columns = [
        "customer_id",
        "store_id",
        "rider_id",
        "city",
        "created_at_ist",
        "status",
        "gmv",
        "discount",
        "delivery_fee",
        "promo_code",
        "promised_minutes",
        "delivered_minutes",
        "is_test"
    ]

    # Find all repeated order IDs
    repeated = raw[raw.duplicated("order_id", keep=False)].copy()

    duplicate_audit = []
    conflict_ids = []

    for order_id, group in repeated.groupby("order_id", sort=False):

        # Count unique business versions for this order ID
        versions = group[compare_columns].drop_duplicates()

        if len(versions) == 1:
            duplicate_audit.append({
                "order_id": order_id,
                "rows_found": len(group),
                "rows_removed": len(group) - 1,
                "decision": "Equivalent duplicate; keep one record"
            })
        else:
            conflict_ids.append(order_id)
            duplicate_audit.append({
                "order_id": order_id,
                "rows_found": len(group),
                "rows_removed": 0,
                "decision": "Conflicting records; set aside for review"
            })

    duplicate_audit_df = pd.DataFrame(duplicate_audit)

    # Remove only equivalent duplicate records.
    # Conflicting IDs are not silently deleted.
    equivalent_ids = set(
        duplicate_audit_df.loc[
            duplicate_audit_df["decision"].str.startswith("Equivalent"),
            "order_id"
        ]
    )

    before = len(raw)

    equivalent_rows = raw[raw["order_id"].isin(equivalent_ids)].copy()
    other_rows = raw[~raw["order_id"].isin(equivalent_ids)].copy()

    equivalent_rows = equivalent_rows.drop_duplicates(
        subset=["order_id", *compare_columns],
        keep="first"
    )

    cleaned = pd.concat(
        [equivalent_rows, other_rows],
        ignore_index=True
    )

    # Save conflicting groups separately for manual review
    conflict_rows = cleaned[
        cleaned["order_id"].isin(conflict_ids)
    ].copy()

    # Business-ready records: exclude conflicts and test orders
    business = cleaned[
        (~cleaned["order_id"].isin(conflict_ids))
        & (~cleaned["is_test"])
    ].copy()

    # Save duplicate audit
    duplicate_audit_df.to_csv(
        AUDIT_DIR / "duplicate_order_audit.csv",
        index=False
    )

    conflict_rows.to_csv(
        AUDIT_DIR / "conflicting_order_records.csv",
        index=False
    )

    summary = {
        "raw_rows": len(raw),
        "raw_exact_duplicate_rows": exact_duplicate_rows,
        "raw_utc_stamped_rows": int(utc_rows),
        "repeated_order_id_rows": len(repeated),
        "repeated_order_id_groups": int(repeated["order_id"].nunique()),
        "conflicting_order_ids": len(conflict_ids),
        "rows_after_equivalent_deduplication": len(cleaned),
        "business_rows_after_test_and_conflict_exclusion": len(business),
        "duplicate_rows_removed": before - len(cleaned)
    }

    pd.DataFrame(
        [summary]
    ).to_csv(
        AUDIT_DIR / "cleaning_summary.csv",
        index=False
    )

    return business, cleaned, summary




# --------------------------------------------------
# REFUND LINKAGE AND ORDER CLASSIFICATION
# --------------------------------------------------

def classify_orders(business_orders):

    df = business_orders.copy()

    # Create original order ID for refund records
    df["original_order_id"] = df["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )

    # Separate delivered, refunded and cancelled records
    delivered = df[df["status"] == "DELIVERED"].copy()
    refunds = df[df["status"] == "REFUNDED"].copy()
    cancelled = df[df["status"] == "CANCELLED"].copy()

    # Link refund rows to their original order
    delivered_ids = set(delivered["order_id"])

    refunds["refund_linked"] = refunds["original_order_id"].isin(
        delivered_ids
    )

    # Keep unlinked refunds for audit rather than deleting them
    linked_refunds = refunds[refunds["refund_linked"]].copy()
    unlinked_refunds = refunds[~refunds["refund_linked"]].copy()

    # Save separate datasets
    delivered.to_csv(
        PROCESSED_DIR / "delivered_orders.csv",
        index=False
    )

    linked_refunds.to_csv(
        PROCESSED_DIR / "refunds_linked.csv",
        index=False
    )

    unlinked_refunds.to_csv(
        AUDIT_DIR / "unlinked_refunds.csv",
        index=False
    )

    cancelled.to_csv(
        PROCESSED_DIR / "cancelled_orders.csv",
        index=False
    )

    # Create classification summary
    summary = pd.DataFrame([
        {"category": "Delivered", "rows": len(delivered)},
        {"category": "Refunded", "rows": len(refunds)},
        {"category": "Linked refunds", "rows": len(linked_refunds)},
        {"category": "Unlinked refunds", "rows": len(unlinked_refunds)},
        {"category": "Cancelled", "rows": len(cancelled)}
    ])

    summary.to_csv(
        AUDIT_DIR / "order_classification_summary.csv",
        index=False
    )

    print("\nOrder classification:")
    print(summary.to_string(index=False))

    return delivered, linked_refunds, unlinked_refunds, cancelled



# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    (
        orders,
        customers,
        stores,
        riders,
        experiment,
        rider_cost,
        cost_sheet
    ) = load_raw_data()

    print("\nStarting order cleaning...")

    business_orders, all_cleaned_orders, summary = clean_orders(orders)
    delivered, refunds, unlinked_refunds, cancelled = classify_orders(
    business_orders
)

    print("\nCleaning summary:")
    for key, value in summary.items():
        print(f"{key}: {value}")

    # Save intermediate cleaned orders.
    # Delivered orders and refunds will be separated after
    # duplicate conflicts and refund-linkage rules are reviewed.
    business_orders.to_csv(
        PROCESSED_DIR / "orders_business_review.csv",
        index=False
    )

    print("\nAudit files saved in reports/audit/")
    print("Review file saved: data/processed/orders_business_review.csv")
# --- Put this at the start of clean_orders(orders), BEFORE touching city/created_at ---
exact_duplicate_rows = int(orders.duplicated().sum())  # will correctly give 1133
raw_utc_stamped_rows = int(orders["created_at"].astype(str).str.endswith("Z").sum())  # 102224

if __name__ == "__main__":
    main()
