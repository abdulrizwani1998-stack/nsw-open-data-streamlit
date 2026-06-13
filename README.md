# NSW Labour Market Dashboard — Streamlit + ABS Open Data

An interactive **Streamlit** dashboard exploring **unemployment rates across Australian states and territories**, with **NSW highlighted** against interstate and average benchmarks. Built from official **Australian Bureau of Statistics (ABS)** Labour Force data (Table 10, workbook `62020010.xlsx`).

> Portfolio project by **Abdul Rafay Rizwani** — Business Data Analyst, Sydney.

---

## Problem statement

Policy makers, journalists, and hiring teams in NSW need a quick read on whether the state's labour market is tightening or loosening **relative to the rest of Australia**. Monthly ABS releases are authoritative but buried in large Excel workbooks. This project turns that release into a **filterable, stakeholder-ready dashboard** with reproducible data prep.

## Business questions answered

1. What is the **latest NSW unemployment rate**, and how does it compare to the **average across states & territories**?
2. How has NSW unemployment **trended since 1978**?
3. Which **state/territory** has the highest and lowest unemployment right now?
4. Is NSW **above or below** the cross-state average in the latest month?

## Headline numbers

*Computed by `scripts/prepare_data.py` from the cleaned dataset — not hand-typed.*

| Metric | Value |
|---|---|
| Period covered | **Feb 1978 → Apr 2026** |
| States / territories | **8** |
| **NSW unemployment (latest)** | **4.5%** |
| **Average across states & territories** | **4.67%** |
| **NSW vs average** | **−0.17 pp** (below average) |
| **NSW change since Feb 1978** | **−3.11 pp** |
| Highest other jurisdiction | **Northern Territory — 5.18%** |
| Lowest other jurisdiction | **Western Australia — 4.31%** |

## Charts

![NSW vs benchmark trend](images/01_unemployment_trend.png)

![Latest rates by state](images/02_regional_breakdown.png)

## What's in the repo

```
nsw-open-data-streamlit/
├── README.md
├── requirements.txt
├── app/streamlit_app.py          # interactive dashboard
├── scripts/
│   ├── get_data.py               # downloads ABS Table 10 workbook
│   ├── prepare_data.py           # parses time series → tidy CSV + summary JSON
│   └── make_readme_charts.py     # static PNGs for README
├── data/
│   └── nsw_labour_dashboard.csv  # committed, dashboard-ready
├── outputs/headline_summary.json
└── images/
```

## How to run

```bash
# 1. Environment (Python 3.11)
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Refresh data from ABS (optional — cleaned CSV already committed)
.venv\Scripts\python.exe scripts\get_data.py
.venv\Scripts\python.exe scripts\prepare_data.py

# 3. Launch the dashboard
.venv\Scripts\streamlit.exe run app/streamlit_app.py
```

On macOS/Linux use `.venv/bin/python` and `.venv/bin/streamlit`.

## Data source & licence

- **Source:** [ABS Labour Force, Australia (6202.0)](https://www.abs.gov.au/statistics/labour/employment-and-unemployment/labour-force-australia/latest-release), Table 10 — labour force status by state and territory.
- **Licence:** ABS material is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. Used here for non-commercial portfolio / educational purposes.
- Raw `.xlsx` downloads are git-ignored under `data/raw/`; the parsed CSV is committed so reviewers can run the app without re-downloading.

## Interview talking points

- **Why Streamlit?** Recruiters can *use* the analysis, not just read a notebook. Filters and KPI cards mirror what you'd ship to a stakeholder who doesn't write SQL.
- **Why Original series?** Seasonally adjusted series are smoother for month-on-month policy discussion, but Original is transparent and matches the raw release; I document that trade-off explicitly.
- **Parsing ABS workbooks:** Series metadata lives on the `Index` sheet; values are split across `Data1`, `Data2`, … keyed by `Series ID`. The prep script joins on ID rather than assuming row/column alignment.
- **Benchmark choice:** Table 10 covers states/territories only (no national row), so the dashboard compares NSW to the **cross-state average** — a defensible benchmark I state clearly rather than implying a national figure that isn't in the table.
