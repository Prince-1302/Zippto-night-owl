
from pathlib import Path
import json
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw" / "source"

def load_csv(filename):
    """Load a CSV file from the raw dataset directory."""
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_csv(path, low_memory=False)


def load_json(filename):
    """Load a JSON file from the raw dataset directory."""
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_all_data():
    """Load all source files."""
    data = {
        "orders": load_csv("orders.csv"),
        "customers": load_csv("customers.csv"),
        "stores": load_csv("stores.csv"),
        "riders": load_csv("riders.csv"),
        "experiment": load_csv("experiment_assignment.csv"),
        "rider_cost": load_csv("cost_rider_by_hour.csv"),
        "cost_sheet": load_json("cost_sheet.json"),
    }

    return data


if __name__ == "__main__":
    datasets = load_all_data()

    for name, df in datasets.items():
        if isinstance(df, pd.DataFrame):
            print(f"\n{name.upper()}")
            print("Shape:", df.shape)
            print("Columns:", df.columns.tolist())
        else:
            print(f"\n{name.upper()}")
            print(df)
