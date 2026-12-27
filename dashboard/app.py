import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIG & CUSTOM CSS
# --------------------------------------------------
st.set_page_config(
    page_title="Zippto Night Owl | Executive Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    .hero-box {
        background: linear-gradient(135deg, #141B2D 0%, #0F172A 60%, #062822 100%);
        border: 1px solid #1E293B;
        border-radius: 14px;
        padding: 1.25rem 1.6rem;
        margin-bottom: 1.2rem;
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .hero-title { font-size: 1.85rem; font-weight: 700; color: #F8FAFC; margin: 0; }
    .hero-sub { font-size: 0.95rem; color: #94A3B8; margin-top: 0.25rem; }
    .kpi-card {
        background: linear-gradient(145deg, #2A1F18 0%, #1F1713 100%);
        border: 1px solid rgba(251, 146, 60, 0.35);
        border-radius: 12px;
        padding: 1rem 1.1rem;
        transition: transform 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: #FB923C;
        box-shadow: 0 6px 20px rgba(251, 146, 60, 0.18);
    }
    .kpi-label { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: #FDBA74; }
    .kpi-value { font-size: 1.55rem; font-weight: 700; color: #FFF7ED; margin-top: 0.25rem; }
    .kpi-sub { font-size: 0.78rem; color: #CBD5E1; margin-top: 0.2rem; }
    .pos { color: #00D09C; }
    .neg { color: #FF5A5F; }
    .amber { color: #F59E0B; }

    /* --- Yellow background for Live Data Chat inputs --- */
    div[data-baseweb="select"] > div,
    div[data-testid="stTextInput"] input {
        background-color: #FEF08A !important;
        color: #1E293B !important;
        border: 1px solid #F59E0B !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] svg {
        color: #1E293B !important;
        fill: #1E293B !important;
    }
    div[data-testid="stTextInput"] input::placeholder {
        color: #475569 !important;
    }
    /* --- Mobile & Laptop Responsiveness --- */
    div[data-testid="stTabs"] button {
        white-space: nowrap;
    }
    @media (max-width: 768px) {
        .hero-box { flex-direction: column; align-items: flex-start; padding: 1rem; }
        .hero-title { font-size: 1.4rem; }
        .kpi-card { margin-bottom: 0.6rem; padding: 0.85rem; }
        .kpi-value { font-size: 1.3rem; }
    }
</style>
""", unsafe_allow_html=True)

# Color palette
PALETTE = {
    "Night": "#F59E0B",
    "Day": "#38BDF8",
    "free_delivery": "#00D09C",
    "control": "#64748B",
    "pos": "#00D09C",
    "neg": "#FF5A5F",
}

def style_fig(fig, height=360):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=20, r=20, t=40, b=20),
        font=dict(family="sans-serif", color="#CBD5E1"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, linecolor="#1E293B")
    fig.update_yaxes(gridcolor="#1E293B", zerolinecolor="#334155")
    return fig

def kpi_card(label, value, sub="", val_class=""):
    return f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {val_class}">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>
    """

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_all():
    p = Path("data/processed")
    r = Path("reports")

    orders = pd.read_parquet(p / "orders_enriched.parquet")
    exp = pd.read_csv(p / "experiment_assignment_cleaned.csv")
    refunds = pd.read_csv(p / "refunds_linked.csv")

    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    refunds["created_at_ist"] = pd.to_datetime(refunds["created_at_ist"], utc=True).dt.tz_convert("Asia/Kolkata")

    orders = orders.merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
    orders["experiment_group"] = orders["experiment_group"].fillna("unassigned")
    orders["week"] = orders["created_at_ist"].dt.to_period("W").astype(str)
    orders["segment"] = np.where(orders["is_night"], "Night", "Day")
    orders["hour_band"] = pd.cut(
        orders["hour"],
        bins=[-1, 3, 5, 11, 17, 21, 23],
        labels=["00–03 (Night)", "04–05", "06–11", "12–17", "18–21", "22–23"]
    ).astype(str)

    refunds["segment"] = np.where(refunds["created_at_ist"].dt.hour.between(0, 3), "Night", "Day")

    unit_econ = pd.read_csv(r / "unit_economics.csv") if (r / "unit_economics.csv").exists() else pd.DataFrame()
    city_cm = pd.read_csv(r / "city_contribution.csv") if (r / "city_contribution.csv").exists() else pd.DataFrame()
    exp_sum = pd.read_csv(r / "experiment_analysis.csv") if (r / "experiment_analysis.csv").exists() else pd.DataFrame()
    exp_wk = pd.read_csv(r / "experiment_weekly_novelty.csv") if (r / "experiment_weekly_novelty.csv").exists() else pd.DataFrame()
    answers = pd.read_csv(r / "answer_table.csv") if (r / "answer_table.csv").exists() else pd.DataFrame()
    store_nights = pd.read_csv(r / "store_nights.csv") if (r / "store_nights.csv").exists() else pd.DataFrame()
    clean_sum = pd.read_csv(r / "audit" / "cleaning_summary.csv") if (r / "audit" / "cleaning_summary.csv").exists() else pd.DataFrame()

    return orders, refunds, unit_econ, city_cm, exp_sum, exp_wk, answers, store_nights, clean_sum

orders, refunds, unit_econ, city_cm, exp_sum, exp_wk, answers, store_nights, clean_sum = load_all()

# --------------------------------------------------
# HERO HEADER (Clean Zippto Logo Badge)
# --------------------------------------------------
st.markdown("""
<div class="hero-box">
    <div style="width:46px; height:46px; border-radius:12px; background:linear-gradient(135deg,#00D09C,#059669); display:flex; align-items:center; justify-content:center; flex-shrink:0; box-shadow:0 4px 14px rgba(0,208,156,0.28);">
        <span style="font-size:24px; font-weight:800; color:#0B0F19; letter-spacing:-0.05em;">Z</span>
    </div>
    <div>
        <div class="hero-title">Zippto Night Owl Analytics</div>
        <div class="hero-sub">Late-Night Delivery (00:00–04:00 IST) Profitability, Unit Economics &amp; Free-Delivery Experiment Readout</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.markdown("## Filters")

post_launch_only = st.sidebar.toggle("Post-Launch Only (28 Sep+)", value=False)

all_cities = sorted(orders["city"].dropna().unique())
sel_cities = st.sidebar.multiselect("City", all_cities, default=all_cities)

sel_segments = st.sidebar.multiselect("Time Segment", ["Night", "Day"], default=["Night", "Day"])

all_bands = sorted(orders["hour_band"].dropna().unique())
sel_bands = st.sidebar.multiselect("Hour Band (IST)", all_bands, default=all_bands)

all_groups = sorted(orders["experiment_group"].dropna().unique())
sel_groups = st.sidebar.multiselect("Experiment Group", all_groups, default=all_groups)

all_weeks = sorted(orders["week"].dropna().unique())
wk_start, wk_end = st.sidebar.select_slider(
    "Week Range",
    options=all_weeks,
    value=(all_weeks[0], all_weeks[-1]),
)
sel_weeks = [w for w in all_weeks if wk_start <= w <= wk_end]

st.sidebar.markdown("---")
st.sidebar.caption("Launch Date: **28 Sep 2026, 00:00 IST**  \nFixed Night Store Cost: **₹2,300/store/night**  \nPackaging: **₹7/order** · Gross Margin: **22%**")

if post_launch_only:
    launch_ts = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
    f = orders[orders["created_at_ist"] >= launch_ts]
else:
    f = orders

f = f[
    f["city"].isin(sel_cities)
    & f["segment"].isin(sel_segments)
    & f["hour_band"].isin(sel_bands)
    & f["experiment_group"].isin(sel_groups)
    & f["week"].isin(sel_weeks)
].copy()

f_ref = refunds[
    refunds["city"].isin(sel_cities)
    & refunds["segment"].isin(sel_segments)
].copy()

# --------------------------------------------------
# TOP KPI ROW
# --------------------------------------------------
total_orders = len(f)
gross_gmv = f["gmv"].sum()
net_gmv = gross_gmv + f_ref["gmv"].sum() if len(f_ref) else gross_gmv
aov = f["gmv"].mean() if total_orders else 0
ontime = f["is_on_time"].mean() * 100 if total_orders else 0
var_cm = f["contribution_before_store"].mean() if total_orders else 0
repeat_rate = (f.groupby("customer_id").size() >= 2).mean() * 100 if total_orders else 0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.markdown(kpi_card("Delivered Orders", f"{total_orders:,}", f"{len(sel_cities)} cities active"), unsafe_allow_html=True)
c2.markdown(kpi_card("Gross GMV", f"₹{gross_gmv/1e7:.2f} Cr", f"₹{gross_gmv:,.0f}"), unsafe_allow_html=True)
c3.markdown(kpi_card("AOV", f"₹{aov:.0f}", "Avg order value"), unsafe_allow_html=True)
c4.markdown(kpi_card("On-Time %", f"{ontime:.1f}%", "Within promised mins", "pos" if ontime >= 80 else "amber"), unsafe_allow_html=True)
c5.markdown(kpi_card("Var. CM / Order", f"₹{var_cm:.1f}", "Before fixed store cost", "pos" if var_cm >= 0 else "neg"), unsafe_allow_html=True)
c6.markdown(kpi_card("Repeat Rate", f"{repeat_rate:.1f}%", "Customers with 2+ orders", "pos"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --------------------------------------------------
# TABS
# --------------------------------------------------
t1, t2, t3, t4, t5, t6, t7 = st.tabs([
    "Executive Overview",
    "Unit Economics",
    "Experiment Analysis",
    "Customer & Refunds",
    "12 Questions & Audit",
    "Bonus Analytics",
    "Live Data Chat",
])

# --- TAB 1: EXECUTIVE OVERVIEW ---
with t1:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Hourly Order Volume (IST)")
        hourly = f.groupby(["hour", "segment"]).size().reset_index(name="orders")
        fig_hr = px.bar(hourly, x="hour", y="orders", color="segment", color_discrete_map=PALETTE, barmode="stack")
        fig_hr.update_xaxes(dtick=1)
        st.plotly_chart(style_fig(fig_hr), use_container_width=True)

    with col2:
        st.subheader("Weekly Order Trend (Night vs Day)")
        weekly = f.groupby(["week", "segment"]).size().reset_index(name="orders")
        fig_wk = px.line(weekly, x="week", y="orders", color="segment", markers=True, color_discrete_map=PALETTE)
        st.plotly_chart(style_fig(fig_wk), use_container_width=True)

    st.subheader("City Performance Snapshot")
    city_snap = f.groupby("city").agg(
        orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        aov=("gmv", "mean"),
        ontime_pct=("is_on_time", lambda s: s.mean() * 100),
        var_cm_per_order=("contribution_before_store", "mean"),
    ).reset_index()
    st.dataframe(
        city_snap.style.format({
            "orders": "{:,}",
            "gross_gmv": "₹{:,.0f}",
            "aov": "₹{:.2f}",
            "ontime_pct": "{:.2f}%",
            "var_cm_per_order": "₹{:.2f}",
        }),
        use_container_width=True,
    )

# --- TAB 2: UNIT ECONOMICS ---
with t2:
    if not unit_econ.empty:
        st.subheader("Night vs Day Unit Economics (Post-Launch, incl. Zero-Order Store Nights)")
        st.dataframe(
            unit_econ.style.format({
                "orders": "{:,}",
                "gmv": "₹{:,.0f}",
                "net_revenue": "₹{:,.0f}",
                "rider_cost": "₹{:,.0f}",
                "packaging_cost": "₹{:,.0f}",
                "store_fixed_cost": "₹{:,.0f}",
                "total_contribution": "₹{:,.0f}",
                "cm_per_order": "₹{:.2f}",
            }),
            use_container_width=True,
        )

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("City Night CM / Order (incl. ₹2,300 Fixed Cost)")
        if not city_cm.empty:
            fig_cm = px.bar(
                city_cm.sort_values("cm_per_order"),
                x="cm_per_order", y="city", orientation="h",
                color="cm_per_order",
                color_continuous_scale=["#FF5A5F", "#F59E0B", "#00D09C"],
                text_auto=".2f",
            )
            st.plotly_chart(style_fig(fig_cm), use_container_width=True)

    with col_b:
        st.subheader("Variable CM / Order by Hour Band")
        hb = f.groupby("hour_band")["contribution_before_store"].mean().reset_index()
        fig_hb = px.bar(
            hb, x="hour_band", y="contribution_before_store",
            color="contribution_before_store",
            color_continuous_scale=["#FF5A5F", "#00D09C"],
            text_auto=".1f",
        )
        st.plotly_chart(style_fig(fig_hb), use_container_width=True)

    if not store_nights.empty:
        zero_nights = int((store_nights["night_order_count"] == 0).sum())
        st.info(f"Total Store-Nights tracked: **{len(store_nights):,}** · Zero-order store-nights retained in fixed cost: **{zero_nights:,}** (₹{zero_nights*2300:,.0f}).")

# --- TAB 3: EXPERIMENT ANALYSIS ---
with t3:
    if not exp_sum.empty:
        st.subheader("Free Delivery vs Control Group")
        st.dataframe(
            exp_sum.style.format({
                "users": "{:,}",
                "converted_users": "{:,}",
                "conversion_rate": "{:.2%}",
                "total_night_orders": "{:,.0f}",
                "orders_per_user": "{:.4f}",
                "avg_var_cm_per_user": "₹{:.2f}",
            }),
            use_container_width=True,
        )

    col_e1, col_e2 = st.columns(2)
    with col_e1:
        if not exp_sum.empty:
            fig_exp = px.bar(
                exp_sum, x="experiment_group", y="orders_per_user",
                color="experiment_group", color_discrete_map=PALETTE, text_auto=".4f",
                title="Night Orders per Assigned User"
            )
            st.plotly_chart(style_fig(fig_exp), use_container_width=True)

    with col_e2:
        if not exp_wk.empty:
            wk_melt = exp_wk.melt(id_vars="week", var_name="experiment_group", value_name="orders")
            fig_nov = px.line(
                wk_melt, x="week", y="orders", color="experiment_group",
                markers=True, color_discrete_map=PALETTE,
                title="Weekly Novelty Effect Check"
            )
            st.plotly_chart(style_fig(fig_nov), use_container_width=True)

# --- TAB 4: CUSTOMER & REFUNDS ---
with t4:
    c_r1, c_r2 = st.columns(2)
    with c_r1:
        st.subheader("Order Frequency Distribution")
        freq = f.groupby("customer_id").size().clip(upper=10).value_counts().sort_index().reset_index()
        freq.columns = ["orders_placed", "customers"]
        fig_f = px.bar(freq, x="orders_placed", y="customers", color_discrete_sequence=["#00D09C"])
        st.plotly_chart(style_fig(fig_f), use_container_width=True)

    with c_r2:
        st.subheader("Refunded GMV by City & Segment")
        if len(f_ref):
            rf = f_ref.groupby(["city", "segment"])["gmv"].sum().abs().reset_index(name="refunded_gmv")
            fig_rf = px.bar(rf, x="city", y="refunded_gmv", color="segment", barmode="group", color_discrete_map=PALETTE)
            st.plotly_chart(style_fig(fig_rf), use_container_width=True)

    st.subheader("Drill-Down: Filtered Orders Sample (Top 100)")
    st.dataframe(
        f[["order_id", "city", "segment", "hour", "gmv", "discount", "delivery_fee", "delivered_minutes", "promised_minutes", "experiment_group", "contribution_before_store"]].head(100),
        use_container_width=True,
    )

# --- TAB 5: 12 QUESTIONS & AUDIT ---
with t5:
    st.subheader("Official 12 Business Questions")
    if not answers.empty:
        st.dataframe(answers, use_container_width=True, hide_index=True)

    st.subheader("Data Quality Audit Summary")
    if not clean_sum.empty:
        st.dataframe(clean_sum, use_container_width=True, hide_index=True)

# --- TAB 6: BONUS ANALYTICS (Bonus 1 & Bonus 2 only) ---
with t6:
    st.subheader("Bonus 1: 4-Week Night Demand Forecast (By City)")
    st.caption("Method: Last-4-week weighted moving average with linear slope damping and ±12% empirical uncertainty band.")

    post_launch_ts = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
    night_hist = orders[(orders["is_night"]) & (orders["created_at_ist"] >= post_launch_ts)].copy()
    wk_city = night_hist.groupby(["week", "city"]).size().reset_index(name="actual_orders").sort_values("week")

    if not wk_city.empty:
        forecast_rows = []
        last_week_start = pd.Period(wk_city["week"].max(), freq="W").start_time
        for city_name, grp in wk_city.groupby("city"):
            vals = grp["actual_orders"].values.astype(float)
            base = vals[-4:].mean() if len(vals) >= 4 else vals.mean()
            slope = (vals[-1] - vals[0]) / max(len(vals) - 1, 1)
            damped_slope = slope * 0.4
            for step in range(1, 5):
                pred = max(0.0, base + damped_slope * step)
                fc_period = (last_week_start + pd.Timedelta(weeks=step)).to_period("W")
                forecast_rows.append({
                    "week": str(fc_period),
                    "city": city_name,
                    "predicted_orders": round(pred),
                    "lower_bound": round(pred * 0.88),
                    "upper_bound": round(pred * 1.12),
                    "type": "Forecast",
                })

        fc_df = pd.DataFrame(forecast_rows)
        actual_plot = wk_city.rename(columns={"actual_orders": "predicted_orders"}).assign(type="Actual")
        combined_fc = pd.concat(
            [actual_plot[["week", "city", "predicted_orders", "type"]], fc_df[["week", "city", "predicted_orders", "type"]]],
            ignore_index=True
        )

        fig_fc = px.line(
            combined_fc, x="week", y="predicted_orders", color="city", line_dash="type",
            markers=True, title="Actual vs 4-Week Night Order Forecast by City"
        )
        st.plotly_chart(style_fig(fig_fc, height=380), use_container_width=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.dataframe(
            fc_df[["week", "city", "predicted_orders", "lower_bound", "upper_bound"]],
            use_container_width=True, hide_index=True
        )

    st.markdown("<br><hr><br>", unsafe_allow_html=True)

    st.subheader("Bonus 2: Do Night Customers Order More During the Day?")
    st.caption("Observational comparison of daytime ordering frequency (post-launch) between Night-Active and Day-Only customers. Note: Correlation does not imply causation.")

    post_all = orders[orders["created_at_ist"] >= post_launch_ts].copy()
    night_custs = set(post_all[post_all["is_night"]]["customer_id"].unique())
    day_only_orders = post_all[~post_all["is_night"]].copy()
    day_per_cust = day_only_orders.groupby("customer_id").agg(
        day_orders=("order_id", "count"),
        day_gmv=("gmv", "sum")
    ).reset_index()
    day_per_cust["cohort"] = np.where(day_per_cust["customer_id"].isin(night_custs), "Night + Day Users", "Day-Only Users")

    cohort_summary = day_per_cust.groupby("cohort").agg(
        customers=("customer_id", "count"),
        avg_day_orders=("day_orders", "mean"),
        avg_day_gmv=("day_gmv", "mean"),
    ).reset_index()

    bcol1, bcol2 = st.columns([1, 1.1])
    with bcol1:
        st.dataframe(
            cohort_summary.style.format({
                "customers": "{:,}",
                "avg_day_orders": "{:.2f}",
                "avg_day_gmv": "₹{:,.0f}",
            }),
            use_container_width=True,
            hide_index=True,
        )
    with bcol2:
        fig_coh = px.bar(
            cohort_summary, x="cohort", y="avg_day_orders", color="cohort",
            color_discrete_sequence=["#00D09C", "#38BDF8"], text_auto=".2f",
            title="Avg Daytime Orders per Customer"
        )
        st.plotly_chart(style_fig(fig_coh, height=310), use_container_width=True)

# --- TAB 7: LIVE DATA CHAT (Dedicated Ask the Data Tab) ---
with t7:
    st.subheader("Live Data Chat")
    st.caption("Ask a question below — every answer is computed live from your cleaned analytical tables.")

    post_launch_ts = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
    post_all = orders[orders["created_at_ist"] >= post_launch_ts].copy()
    night_hist = post_all[post_all["is_night"]].copy()

    sample_q = st.selectbox(
        "Quick sample questions:",
        [
            "Type your own below...",
            "Which city has the lowest night margin?",
            "What is the night refund rate vs day?",
            "Which week had the highest night orders?",
            "Did free delivery increase night orders?",
            "What is the break-even orders per store per night?",
        ],
    )
    st.markdown("<br>", unsafe_allow_html=True)
    user_q = st.text_input(
        "Your question:",
        value="" if sample_q == "Type your own below..." else sample_q,
        placeholder="e.g., Which city has the lowest night margin?"
    )

    if user_q:
        q = user_q.lower()
        if "lowest" in q or "worst" in q or "margin" in q:
            if not city_cm.empty:
                worst = city_cm.sort_values("cm_per_order").iloc[0]
                best = city_cm.sort_values("cm_per_order").iloc[-1]
                st.success(f"**{worst['city']}** has the lowest night contribution margin at **₹{worst['cm_per_order']:.2f}/order** ({int(worst['night_orders']):,} orders). **{best['city']}** is closest to break-even at **₹{best['cm_per_order']:.2f}/order**.")
        elif "refund" in q:
            n_ref = refunds[refunds["segment"] == "Night"]["gmv"].abs().sum()
            d_ref = refunds[refunds["segment"] == "Day"]["gmv"].abs().sum()
            n_gmv = post_all[post_all["is_night"]]["gmv"].sum()
            d_gmv = post_all[~post_all["is_night"]]["gmv"].sum()
            st.success(f"Night refund rate: **{n_ref/n_gmv*100:.2f}%** vs Day refund rate: **{d_ref/d_gmv*100:.2f}%** (post-launch).")
        elif "highest" in q or "peak" in q or "week" in q:
            wk_tot = night_hist.groupby("week").size().sort_values(ascending=False)
            st.success(f"Peak night-order week: **{wk_tot.index[0]}** with **{int(wk_tot.iloc[0]):,}** night orders.")
        elif "free delivery" in q or "experiment" in q or "lift" in q:
            if not exp_sum.empty:
                f_val = exp_sum.loc[exp_sum["experiment_group"] == "free_delivery", "orders_per_user"].values[0]
                c_val = exp_sum.loc[exp_sum["experiment_group"] == "control", "orders_per_user"].values[0]
                lift = (f_val - c_val) / c_val * 100
                st.success(f"Yes — Free Delivery increased night orders/user from **{c_val:.4f}** (Control) to **{f_val:.4f}** (Treatment), a **+{lift:.2f}% lift**.")
        elif "break" in q or "even" in q or "store" in q:
            var_cm_night = night_hist["contribution_before_store"].mean()
            be = 2300.0 / var_cm_night if var_cm_night > 0 else 0
            st.success(f"At **₹{var_cm_night:.2f}** variable CM/order and **₹2,300** fixed store cost/night, break-even is **~{be:.1f} orders/store/night**.")
        else:
            st.info("Try asking about: **lowest margin city**, **refund rate**, **peak week**, **free delivery lift**, or **break-even orders**.")