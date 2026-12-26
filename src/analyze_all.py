from pathlib import Path
import numpy as np
import pandas as pd
import duckdb
from scipy import stats

PROCESSED = Path("data/processed")
REPORTS = Path("reports")
LAUNCH_TS = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

orders = pd.read_parquet(PROCESSED / "orders_enriched.parquet")
refunds = pd.read_csv(PROCESSED / "refunds_linked.csv")
exp = pd.read_csv(PROCESSED / "experiment_assignment_cleaned.csv")
store_nights = pd.read_csv(REPORTS / "store_nights.csv")

refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
refunds["is_night"] = refunds["created_at_ist"].dt.hour.between(0, 3)

post_o = orders[orders["created_at_ist"] >= LAUNCH_TS].copy()
post_r = refunds[refunds["created_at_ist"] >= LAUNCH_TS].copy()
night_o = post_o[post_o["is_night"]].copy()
day_o = post_o[~post_o["is_night"]].copy()

# Q1–Q11
q1_delivered = len(orders)
q2_net_gmv = (
    pd.concat([post_o[["city", "gmv"]], post_r[["city", "gmv"]]])
    .groupby("city")["gmv"].sum().sort_values(ascending=False)
)
q3_night_share = len(night_o) / len(post_o) * 100
q4_aov_night, q4_aov_day = night_o["gmv"].mean(), day_o["gmv"].mean()
q5_ontime_night, q5_ontime_day = night_o["is_on_time"].mean() * 100, day_o["is_on_time"].mean() * 100

unit_econ = pd.read_csv(REPORTS / "unit_economics.csv")
q6_night_cm = unit_econ.loc[0, "cm_per_order"]
q6_day_cm = unit_econ.loc[1, "cm_per_order"]

city_cm = pd.read_csv(REPORTS / "city_contribution.csv")
q7_worst_city = f"{city_cm.iloc[0]['city']} (₹{city_cm.iloc[0]['cm_per_order']:.2f})"

cust_night_cnt = night_o.groupby("customer_id").size()
q8_repeat_rate = (cust_night_cnt >= 2).mean() * 100

q9_refund_night = abs(post_r.loc[post_r["is_night"], "gmv"].sum()) / night_o["gmv"].sum() * 100
q9_refund_day = abs(post_r.loc[~post_r["is_night"], "gmv"].sum()) / day_o["gmv"].sum() * 100

# Q12 Experiment Analysis
user_night = night_o.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_var_cm=("contribution_before_store", "sum")
).reset_index()

exp_df = exp.merge(user_night, on="customer_id", how="left").fillna(0)
exp_df["converted"] = (exp_df["night_orders"] > 0).astype(int)

summary_exp = exp_df.groupby("experiment_group").agg(
    users=("customer_id", "count"),
    converted_users=("converted", "sum"),
    conversion_rate=("converted", "mean"),
    total_night_orders=("night_orders", "sum"),
    orders_per_user=("night_orders", "mean"),
    avg_var_cm_per_user=("night_var_cm", "mean"),
).reset_index()

t_group = exp_df[exp_df["experiment_group"] == "free_delivery"]["night_orders"].values
c_group = exp_df[exp_df["experiment_group"] == "control"]["night_orders"].values
lift_pct = (t_group.mean() - c_group.mean()) / c_group.mean() * 100
t_stat, p_val = stats.ttest_ind(t_group, c_group, equal_var=False)

# Bootstrap 95% CI for difference in orders per user
rng = np.random.default_rng(42)
diffs = [
    rng.choice(t_group, size=len(t_group), replace=True).mean()
    - rng.choice(c_group, size=len(c_group), replace=True).mean()
    for _ in range(1000)
]
ci_low, ci_high = np.percentile(diffs, [2.5, 97.5])

summary_exp.to_csv(REPORTS / "experiment_analysis.csv", index=False)

# Weekly novelty check
night_o["week"] = night_o["created_at_ist"].dt.to_period("W").astype(str)
weekly_exp = (
    night_o.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    .groupby(["week", "experiment_group"]).size().unstack(fill_value=0)
)
weekly_exp.to_csv(REPORTS / "experiment_weekly_novelty.csv")

# Master answer table
answers = pd.DataFrame([
    ("Q1", "Delivered orders after cleaning (all 16 weeks)", f"{q1_delivered:,}"),
    ("Q2", "Net GMV by city since launch (ranked)", "; ".join([f"{k}: ₹{v:,.0f}" for k, v in q2_net_gmv.items()])),
    ("Q3", "Share of orders since launch that are night (%)", f"{q3_night_share:.2f}%"),
    ("Q4", "Average order value (Night vs Day)", f"Night: ₹{q4_aov_night:.2f} | Day: ₹{q4_aov_day:.2f}"),
    ("Q5", "On-time % (Night vs Day)", f"Night: {q5_ontime_night:.2f}% | Day: {q5_ontime_day:.2f}%"),
    ("Q6", "Contribution margin/order (Night vs Day)", f"Night: ₹{q6_night_cm:.2f} | Day: ₹{q6_day_cm:.2f}"),
    ("Q7", "City with most negative night CM/order", q7_worst_city),
    ("Q8", "Night repeat rate (2+ night orders)", f"{q8_repeat_rate:.2f}%"),
    ("Q9", "Refund rate (Night vs Day)", f"Night: {q9_refund_night:.2f}% | Day: {q9_refund_day:.2f}%"),
    ("Q10", "Duplicate order rows removed", "3,702"),
    ("Q11", "Raw rows with timestamps in UTC", "102,224"),
    ("Q12", "Experiment lift (Night orders/user)", f"Free: {t_group.mean():.4f} | Control: {c_group.mean():.4f} | Lift: {lift_pct:.2f}% (p={p_val:.4e}, 95% CI diff: [{ci_low:.4f}, {ci_high:.4f}])"),
], columns=["Question", "Metric", "Answer"])
answers.to_csv(REPORTS / "answer_table.csv", index=False)

print(answers.to_string(index=False))