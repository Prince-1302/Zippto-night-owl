# Zipp to Night Owl Analytics

An end-to-end data analytics project investigating whether late-night grocery deliveries are profitable for Zipp to.

## Business Problem

Zipp to is a 10-minute grocery delivery application that recently launched midnight-to-4 AM delivery across four cities.

The company waived delivery fees for a randomly selected group of users.

The CFO wants to understand whether late-night operations are generating profits or losses, while the growth team wants to evaluate whether free delivery improves customer behaviour.

This project uses transaction data and operational cost information to answer these questions through data analysis.

## Project Objectives

- Evaluate night versus day delivery profitability.
- Calculate contribution margin per order.
- Analyse customer ordering and repeat behaviour.
- Compare delivery performance across time periods.
- Evaluate the free-delivery experiment.
- Identify city-level operational inefficiencies.
- Provide evidence-based recommendations to the CFO.

## Dataset

The project uses the Zipp to Night Owl competition dataset.

It includes:

- Orders and transaction records.
- Customer information.
- Store information.
- Rider information.
- Experiment assignments.
- Hourly rider costs.
- Night store operating costs.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data cleaning |
| NumPy | Numerical calculations |
| DuckDB | SQL analytics |
| PyArrow | Parquet processing |
| SciPy | Statistical testing |
| Statsmodels | Experiment analysis |
| Plotly | Interactive visualisations |
| Streamlit | Dashboard development |
| Git and GitHub | Version control |
| Pytest | Automated data-quality verification |

## Project Structure

```text
zippto-night-owl/
│
├── .streamlit/
│   └── config.toml                 # Dark-mode theme configuration
│
├── data/
│   ├── raw/source/                 # Original dataset (unchanged)
│   ├── interim/
│   └── processed/                  # Cleaned CSVs, JSON & orders_enriched.parquet
│
├── notebooks/
│
├── src/
│   ├── load_data.py
│   ├── explore_data.py
│   ├── clean_data.py
│   ├── prepare_dimensions.py
│   ├── metrics.py                  # Unit economics & store-night fixed costs
│   └── analyze_all.py              # 12 business questions & experiment analysis
│
├── sql/
│
├── reports/
│   ├── figures/
│   ├── audit/                      # Data quality audit logs & cleaning rules
│   ├── answer_table.csv
│   ├── unit_economics.csv
│   ├── city_contribution.csv
│   ├── store_nights.csv
│   ├── experiment_analysis.csv
│   ├── experiment_weekly_novelty.csv
│   └── cfo_memo.md                 # 1-page CFO memo & AI judgment (M6 & M7)
│
├── tests/
│   └── test_cleaning.py            # Automated pytest validation checks
│
├── dashboard/
│   └── app.py                      # Interactive Streamlit dashboard
│
├── README.md
└── requirements.txt

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Prince-1302/Zippto-night-owl.git
cd zippto-night-owl
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Add the dataset

Extract the original competition dataset into:

```text
data/raw/source/
```

Keep the original source files unchanged.

### 6. Run exploratory analysis

```bash
python src/explore_data.py
```
### 7. Run the pipeline & dashboard

```bash
python src/explore_data.py
python src/prepare_dimensions.py
python src/metrics.py
python src/analyze_all.py
python -m pytest tests/test_cleaning.py -v
streamlit run dashboard/app.py

## Analysis Roadmap

- [x] Phase 1: Environment setup and exploratory data analysis.
- [x] Phase 2: Data cleaning and validation.
- [x] Phase 3: Unit economics and business metrics.
- [x] Phase 4: SQL analysis and twelve business questions.
- [x] Phase 5: Free-delivery experiment analysis.
- [x] Phase 6: Interactive dashboard (deployed publicly).
- [x] Phase 7: Final report and CFO recommendations.

## Project Status

**Completed:** All phases (1–7) are finalized, verified with `pytest`, and deployed publicly on Streamlit Cloud.

## Project Status

**Live Dashboard:** [https://zippto-night-owl-prince.streamlit.app/](https://zippto-night-owl-prince.streamlit.app/)  
**CFO Executive Memo:** [reports/cfo_memo.md](reports/cfo_memo.md)  
**Answer Table (Q1–Q12):** [reports/answer_table.csv](reports/answer_table.csv)

## Key Findings Summary

- **Executive Recommendation:** **Modify (Do Not Shut Down).** Night orders are **variable-margin positive** (+₹48.71/order before fixed store costs). The net loss of **-₹21.52/order** (-₹6.32 L total) is driven entirely by the ₹2,300/store/night fixed cost spread across low order volume in Hyderabad and Gurugram.
- **City-Level Night Contribution Margin (incl. fixed store cost):**
  - **Bengaluru:** 10,070 orders | **-₹1.77/order** (near break-even)
  - **Mumbai:** 8,973 orders | **-₹9.41/order**
  - **Gurugram:** 5,239 orders | **-₹50.65/order**
  - **Hyderabad:** 5,061 orders | **-₹52.14/order**
- **Data Quality (M1):** Cleaned **316,981** delivered orders across 16 weeks, removed **3,702** duplicate order rows, converted **102,224** raw UTC timestamps to IST prior to night classification, and achieved **100% refund linkage** (10,005/10,005 refunds).
- **Free-Delivery Experiment (M4):** Free Delivery generated **0.7467** night orders/user vs. **0.6501** in Control — a **+14.85% lift** (*p* = 1.66 × 10⁻¹⁰, 95% CI diff: `[0.0678, 0.1258]`).
- **Retention & SLA:** Night repeat rate is **85.72%**, with **80.31%** on-time delivery (vs. 66.58% day). Night refund rate is **3.71%** (vs. 1.66% day).

## Author

Prince Kumar

GitHub: https://github.com/Prince-1302

