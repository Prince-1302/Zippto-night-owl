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

## Project Structure

```text
zippto-night-owl/
│
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
│
├── notebooks/
│
├── src/
│   ├── load_data.py
│   ├── explore_data.py
│   ├── clean_data.py
│   ├── quality_report.py
│   └── metrics.py
│
├── sql/
├── reports/
│   ├── figures/
│   └── audit/
│
├── tests/
├── dashboard/
│
├── README.md
└── requirements.txt
```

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

## Analysis Roadmap

- Phase 1: Environment setup and exploratory data analysis.
- Phase 2: Data cleaning and validation.
- Phase 3: Unit economics and business metrics.
- Phase 4: SQL analysis and twelve business questions.
- Phase 5: Free-delivery experiment analysis.
- Phase 6: Interactive dashboard.
- Phase 7: Final report and CFO recommendations.

## Project Status

Currently working on Phase 1: Environment setup and exploratory data analysis.

## Author

Prince Kumar

GitHub: https://github.com/Prince-1302

