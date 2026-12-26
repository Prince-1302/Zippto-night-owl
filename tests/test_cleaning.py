from pathlib import Path
import pandas as pd

P = Path("data/processed")

def test_delivered_unique_and_status():
    df = pd.read_csv(P / "delivered_orders.csv")
    assert df["order_id"].is_unique
    assert (df["status"] == "DELIVERED").all()
    assert not df["is_test"].any()

def test_refunds_negative_and_linked():
    df = pd.read_csv(P / "refunds_linked.csv")
    assert (df["gmv"] < 0).all()
    assert df["refund_linked"].all()

def test_cities_standardized():
    valid = {"Mumbai", "Bengaluru", "Gurugram", "Hyderabad"}
    for f in ["delivered_orders.csv", "customers_cleaned.csv", "stores_cleaned.csv", "riders_cleaned.csv"]:
        df = pd.read_csv(P / f)
        assert set(df["city"].dropna()).issubset(valid)