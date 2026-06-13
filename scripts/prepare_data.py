"""Build dashboard-ready NSW-focused labour market CSV from ABS Table 10."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "62020010.xlsx"
OUT_PATH = PROJECT_ROOT / "data" / "nsw_labour_dashboard.csv"
SUMMARY_PATH = PROJECT_ROOT / "outputs" / "headline_summary.json"

STATE_NAMES = (
    "Australia",
    "New South Wales",
    "Victoria",
    "Queensland",
    "South Australia",
    "Western Australia",
    "Tasmania",
    "Northern Territory",
    "Australian Capital Territory",
)


def classify_region_group(region: str) -> str:
    if region == "New South Wales":
        return "NSW"
    if region == "Australia":
        return "National benchmark"
    return "Other states & territories"


def parse_series_description(text: str) -> str | None:
    if "Unemployment rate ;  Persons ;" not in text:
        return None
    if "Original" not in text:
        return None
    if "Males" in text or "Females" in text:
        return None
    if "looked for" in text:
        return None
    for state in STATE_NAMES:
        if f"> {state} ;" in text:
            return state
    return None


def load_abs_timeseries(workbook: Path) -> pd.DataFrame:
    index = pd.read_excel(workbook, sheet_name="Index", header=None)
    xl = pd.ExcelFile(workbook)
    data_sheets = [name for name in xl.sheet_names if name.startswith("Data")]

    records: list[dict] = []
    for sheet in data_sheets:
        data = pd.read_excel(workbook, sheet_name=sheet, header=None)
        series_ids = data.iloc[9].tolist()
        dates = data.iloc[10:, 0]
        values = data.iloc[10:, 1:]

        for col_idx, series_id in enumerate(series_ids[1:], start=1):
            if not isinstance(series_id, str) or not series_id.strip():
                continue
            meta_row = index[index[4].astype(str).str.strip() == series_id.strip()]
            if meta_row.empty:
                continue
            description = " ".join(str(x) for x in meta_row.iloc[0, :4].tolist() if pd.notna(x))
            region = parse_series_description(description)
            if not region:
                continue
            series_values = values.iloc[:, col_idx - 1]
            for dt, val in zip(dates, series_values, strict=False):
                if pd.isna(dt) or pd.isna(val):
                    continue
                records.append(
                    {
                        "date": pd.to_datetime(dt),
                        "region": region,
                        "region_group": classify_region_group(region),
                        "unemployment_rate": float(val),
                        "series_id": series_id.strip(),
                    }
                )

    df = pd.DataFrame(records)
    if df.empty:
        return df
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_label"] = df["date"].dt.strftime("%b-%Y")
    return df.sort_values(["date", "region"]).reset_index(drop=True)


def build_summary(df: pd.DataFrame) -> dict:
    latest_date = df["date"].max()
    earliest_date = df["date"].min()
    latest = df[df["date"] == latest_date]
    earliest = df[df["date"] == earliest_date]
    nsw_latest = latest.loc[latest["region"] == "New South Wales", "unemployment_rate"].iloc[0]
    nsw_earliest = earliest.loc[earliest["region"] == "New South Wales", "unemployment_rate"].iloc[0]
    if "Australia" in latest["region"].values:
        benchmark_latest = latest.loc[latest["region"] == "Australia", "unemployment_rate"].iloc[0]
        benchmark_label = "Australia (national)"
    else:
        benchmark_latest = latest["unemployment_rate"].mean()
        benchmark_label = "Average across states & territories"
    others = latest[latest["region_group"] == "Other states & territories"]
    highest = others.loc[others["unemployment_rate"].idxmax()]
    lowest = others.loc[others["unemployment_rate"].idxmin()]
    return {
        "rows": int(len(df)),
        "regions": int(df["region"].nunique()),
        "date_min": str(earliest_date.date()),
        "date_max": str(latest_date.date()),
        "nsw_unemployment_pct": round(float(nsw_latest), 2),
        "benchmark_unemployment_pct": round(float(benchmark_latest), 2),
        "benchmark_label": benchmark_label,
        "nsw_vs_benchmark_pp": round(float(nsw_latest - benchmark_latest), 2),
        "nsw_change_since_start_pp": round(float(nsw_latest - nsw_earliest), 2),
        "highest_other_state": str(highest["region"]),
        "highest_other_rate_pct": round(float(highest["unemployment_rate"]), 2),
        "lowest_other_state": str(lowest["region"]),
        "lowest_other_rate_pct": round(float(lowest["unemployment_rate"]), 2),
    }


def main() -> int:
    if not RAW_PATH.exists():
        print(f"Missing {RAW_PATH}. Run: py -3.11 scripts/get_data.py", file=sys.stderr)
        return 1

    df = load_abs_timeseries(RAW_PATH)
    if df.empty:
        print("No unemployment series parsed — check workbook format.", file=sys.stderr)
        return 1

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)
    summary = build_summary(df)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(df):,} rows, {summary['regions']} regions)")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
