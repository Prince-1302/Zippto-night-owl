from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED = PROJECT_ROOT / "data" / "processed"
REPORTS = PROJECT_ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

LAUNCH_TS = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

def main():
    orders = pd.read_csv(PROCESSED / "delivered_orders.csv")
    refunds = pd.read_csv(PROCESSED / "refunds_linked.csv")
    stores = pd.read_csv(PROCESSED / "stores_cleaned.csv")
    rider_cost = pd.read_csv(PROCESSED / "rider_cost_cleaned.csv")
    cost_sheet = json.loads((PROCESSED / "cost_sheet.json").read_text(encoding="utf-8"))

    gm_rate = cost_sheet["gross_margin_on_goods"]          # 0.22
    pkg_cost = cost_sheet["packaging_cost_per_order"]      # 7.0
    night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]  # 2300.0

    # Parse IST timestamps consistently
    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")

    orders["hour"] = orders["created_at_ist"].dt.hour
    orders["order_date"] = orders["created_at_ist"].dt.date
    orders["is_night"] = orders["hour"].between(0, 3)
    orders["is_on_time"] = orders["delivered_minutes"] <= orders["promised_minutes"]

    # Attach hourly rider cost
    orders = orders.merge(rider_cost, on="hour", how="left", validate="many_to_one")
    assert orders["rider_cost_per_order"].notna().all(), "Missing rider cost for an hour!"

    # Per-order variable economics
    orders["net_revenue"] = (orders["gmv"] - orders["discount"]) * gm_rate + orders["delivery_fee"]
    orders["contribution_before_store"] = orders["net_revenue"] - orders["rider_cost_per_order"] - pkg_cost

    # Save enriched delivered orders for dashboard & SQL
    orders.to_parquet(PROCESSED / "orders_enriched.parquet", index=False)

    # Filter since launch
    post_launch = orders[orders["created_at_ist"] >= LAUNCH_TS].copy()
    night_orders = post_launch[post_launch["is_night"]].copy()
    day_orders = post_launch[~post_launch["is_night"]].copy()

    # Complete store-night grid (including zero-order nights)
    night_stores = stores[stores["night_enabled"]].copy()
    all_dates = pd.date_range(start=LAUNCH_TS.date(), end=post_launch["order_date"].max(), freq="D").date
    store_nights = pd.MultiIndex.from_product(
        [night_stores["store_id"], all_dates], names=["store_id", "order_date"]
    ).to_frame(index=False).merge(night_stores[["store_id", "city"]], on="store_id", how="left")

    counts = night_orders.groupby(["store_id", "order_date"]).size().reset_index(name="night_order_count")
    store_nights = store_nights.merge(counts, on=["store_id", "order_date"], how="left")
    store_nights["night_order_count"] = store_nights["night_order_count"].fillna(0)
    store_nights["store_cost"] = night_store_cost
    store_nights.to_csv(REPORTS / "store_nights.csv", index=False)

    # Overall summary
    total_night_store_cost = store_nights["store_cost"].sum()
    night_cm_per_order = (night_orders["contribution_before_store"].sum() - total_night_store_cost) / len(night_orders)
    day_cm_per_order = day_orders["contribution_before_store"].mean()

    unit_econ = pd.DataFrame([
        {"segment": "Night (00:00-03:59 IST)", "orders": len(night_orders),
         "gmv": night_orders["gmv"].sum(), "net_revenue": night_orders["net_revenue"].sum(),
         "rider_cost": night_orders["rider_cost_per_order"].sum(),
         "packaging_cost": len(night_orders) * pkg_cost,
         "store_fixed_cost": total_night_store_cost,
         "total_contribution": night_orders["contribution_before_store"].sum() - total_night_store_cost,
         "cm_per_order": night_cm_per_order},
        {"segment": "Day (04:00-23:59 IST)", "orders": len(day_orders),
         "gmv": day_orders["gmv"].sum(), "net_revenue": day_orders["net_revenue"].sum(),
         "rider_cost": day_orders["rider_cost_per_order"].sum(),
         "packaging_cost": len(day_orders) * pkg_cost,
         "store_fixed_cost": 0.0,
         "total_contribution": day_orders["contribution_before_store"].sum(),
         "cm_per_order": day_cm_per_order},
    ])
    unit_econ.to_csv(REPORTS / "unit_economics.csv", index=False)

    # City-level night contribution margin
    city_var = night_orders.groupby("city").agg(
        night_orders=("order_id", "count"),
        variable_contribution=("contribution_before_store", "sum")
    )
    city_fix = store_nights.groupby("city")["store_cost"].sum().rename("fixed_store_cost")
    city_cm = city_var.join(city_fix, how="outer").fillna(0)
    city_cm["total_contribution"] = city_cm["variable_contribution"] - city_cm["fixed_store_cost"]
    city_cm["cm_per_order"] = city_cm["total_contribution"] / city_cm["night_orders"]
    city_cm = city_cm.sort_values("cm_per_order").reset_index()
    city_cm.to_csv(REPORTS / "city_contribution.csv", index=False)

    print("\n=== UNIT ECONOMICS ===")
    print(unit_econ.to_string(index=False))
    print("\n=== CITY NIGHT MARGIN (Worst at top) ===")
    print(city_cm.to_string(index=False))

if __name__ == "__main__":
    main()