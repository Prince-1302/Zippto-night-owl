from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "source"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

CITY_MAP = {
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}

def clean_city(series):
    return series.astype("string").str.strip().str.lower().map(CITY_MAP)

customers = pd.read_csv(RAW_DIR / "customers.csv")
stores = pd.read_csv(RAW_DIR / "stores.csv")
riders = pd.read_csv(RAW_DIR / "riders.csv")
experiment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
rider_cost = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")
cost_sheet = json.loads((RAW_DIR / "cost_sheet.json").read_text(encoding="utf-8"))

customers["city"] = clean_city(customers["city"])
stores["city"] = clean_city(stores["city"])
riders["city"] = clean_city(riders["city"])
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], errors="coerce", utc=True
).dt.tz_convert("Asia/Kolkata")

customers.to_csv(PROCESSED_DIR / "customers_cleaned.csv", index=False)
stores.to_csv(PROCESSED_DIR / "stores_cleaned.csv", index=False)
riders.to_csv(PROCESSED_DIR / "riders_cleaned.csv", index=False)
experiment.to_csv(PROCESSED_DIR / "experiment_assignment_cleaned.csv", index=False)
rider_cost.to_csv(PROCESSED_DIR / "rider_cost_cleaned.csv", index=False)
(PROCESSED_DIR / "cost_sheet.json").write_text(json.dumps(cost_sheet, indent=4), encoding="utf-8")

print("Dimension files saved successfully!")