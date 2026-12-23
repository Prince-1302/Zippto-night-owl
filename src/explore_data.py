
from pathlib import Path
import pandas as pd

from load_data import load_all_data


# ---------------------------------
# PROJECT PATHS
# ---------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

AUDIT_DIR = PROJECT_ROOT / "reports" / "audit"

AUDIT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------
# EDA FUNCTION
# ---------------------------------

def explore_dataset(name, df):

    print("\n" + "=" * 60)
    print(f"DATASET: {name.upper()}")
    print("=" * 60)

    print("\nShape:", df.shape)

    print("\nFirst five rows:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nExact duplicate rows:")
    print(df.duplicated().sum())


# ---------------------------------
# 1. DATASET INVENTORY
# ---------------------------------

def generate_inventory(datasets):

    records = []

    for name, df in datasets.items():

        if not isinstance(df, pd.DataFrame):
            continue

        records.append({
            "dataset": name,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "duplicate_rows": int(df.duplicated().sum()),
            "total_missing_values": int(
                df.isnull().sum().sum()
            )
        })

    inventory = pd.DataFrame(records)

    inventory.to_csv(
        AUDIT_DIR / "dataset_inventory.csv",
        index=False
    )

    print("\nDataset inventory saved.")


# ---------------------------------
# 2. MISSING VALUE SUMMARY
# ---------------------------------

def generate_missing_summary(datasets):

    records = []

    for name, df in datasets.items():

        if not isinstance(df, pd.DataFrame):
            continue

        for column in df.columns:

            missing = int(df[column].isnull().sum())

            records.append({
                "dataset": name,
                "column": column,
                "missing_values": missing,
                "missing_percentage": round(
                    missing / len(df) * 100, 2
                ) if len(df) else 0
            })

    missing_df = pd.DataFrame(records)

    missing_df.to_csv(
        AUDIT_DIR / "missing_values.csv",
        index=False
    )

    print("\nMissing-value report saved.")


# ---------------------------------
# 3. DUPLICATE SUMMARY
# ---------------------------------

def generate_duplicate_summary(datasets):

    records = []

    for name, df in datasets.items():

        if not isinstance(df, pd.DataFrame):
            continue

        records.append({
            "dataset": name,
            "total_rows": len(df),
            "exact_duplicate_rows": int(
                df.duplicated().sum()
            )
        })

        # Check logical duplicate IDs
        for col in df.columns:

            if col.endswith("_id") or col == "order_id":

                records[-1][
                    f"duplicate_{col}_rows"
                ] = int(
                    df[col].duplicated().sum()
                )

    duplicate_df = pd.DataFrame(records)

    duplicate_df.to_csv(
        AUDIT_DIR / "duplicate_summary.csv",
        index=False
    )

    print("\nDuplicate summary saved.")


# ---------------------------------
# 4. CITY VARIATIONS
# ---------------------------------

def generate_city_variations(datasets):

    records = []

    for name, df in datasets.items():

        if not isinstance(df, pd.DataFrame):
            continue

        for column in df.columns:

            if column.lower() == "city":

                city_counts = (
                    df[column]
                    .astype("string")
                    .str.strip()
                    .value_counts(dropna=False)
                )

                for city, count in city_counts.items():

                    records.append({
                        "dataset": name,
                        "column": column,
                        "original_city": str(city),
                        "count": int(count)
                    })

    city_df = pd.DataFrame(records)

    city_df.to_csv(
        AUDIT_DIR / "city_variations.csv",
        index=False
    )

    print("\nCity variations saved.")


# ---------------------------------
# 5. ORDER STATUS DISTRIBUTION
# ---------------------------------

def generate_status_distribution(datasets):

    if "orders" not in datasets:
        return

    orders = datasets["orders"]

    if "status" not in orders.columns:
        print("Status column not found.")
        return

    status_df = (
        orders["status"]
        .value_counts(dropna=False)
        .reset_index()
    )

    status_df.columns = [
        "order_status",
        "order_count"
    ]

    status_df.to_csv(
        AUDIT_DIR / "status_distribution.csv",
        index=False
    )

    print("\nOrder status distribution saved.")


# ---------------------------------
# 6. UNIQUE VALUE SUMMARY
# ---------------------------------

def generate_unique_summary(datasets):

    records = []

    for name, df in datasets.items():

        if not isinstance(df, pd.DataFrame):
            continue

        for column in df.columns:

            records.append({
                "dataset": name,
                "column": column,
                "unique_values": int(
                    df[column].nunique(dropna=True)
                )
            })

    unique_df = pd.DataFrame(records)

    unique_df.to_csv(
        AUDIT_DIR / "unique_value_summary.csv",
        index=False
    )

    print("\nUnique-value summary saved.")


# ---------------------------------
# MAIN FUNCTION
# ---------------------------------

def main():

    print("Loading datasets...")

    datasets = load_all_data()

    # Print EDA information
    for name, df in datasets.items():

        if isinstance(df, pd.DataFrame):
            explore_dataset(name, df)

    # Generate reports
    generate_inventory(datasets)

    generate_missing_summary(datasets)

    generate_duplicate_summary(datasets)

    generate_city_variations(datasets)

    generate_status_distribution(datasets)

    generate_unique_summary(datasets)

    print("\n" + "=" * 60)
    print("DAY 1 EDA REPORTS GENERATED SUCCESSFULLY!")
    print("Location:", AUDIT_DIR)
    print("=" * 60)


if __name__ == "__main__":
    main()
