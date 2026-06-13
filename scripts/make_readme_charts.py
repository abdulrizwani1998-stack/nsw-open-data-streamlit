"""Generate static chart images for the README from the cleaned CSV."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "nsw_labour_dashboard.csv"
IMAGE_DIR = PROJECT_ROOT / "images"


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    if "Australia" in df["region"].values:
        trend = df[df["region"].isin(["New South Wales", "Australia"])].copy()
        trend["region"] = trend["region"].replace({"New South Wales": "NSW", "Australia": "National"})
        title = "Unemployment rate — NSW vs national benchmark"
    else:
        avg = df.groupby("date", as_index=False)["unemployment_rate"].mean().assign(region="Average")
        nsw = df[df["region"] == "New South Wales"].copy()
        nsw["region"] = "NSW"
        trend = pd.concat([nsw, avg], ignore_index=True)
        title = "Unemployment rate — NSW vs average (states & territories)"
    plt.figure(figsize=(10, 5))
    for region, sub in trend.groupby("region"):
        plt.plot(sub["date"], sub["unemployment_rate"], label=region, linewidth=2)
    plt.title(title)
    plt.ylabel("Unemployment rate (%)")
    plt.xlabel("Month")
    plt.legend()
    plt.tight_layout()
    plt.savefig(IMAGE_DIR / "01_unemployment_trend.png", dpi=150)
    plt.close()

    latest = df[df["date"] == df["date"].max()].sort_values("unemployment_rate")
    plt.figure(figsize=(10, 6))
    colors = ["#0A66C2" if r == "New South Wales" else "#888888" if r == "Australia" else "#2a9d8f" for r in latest["region"]]
    plt.barh(latest["region"], latest["unemployment_rate"], color=colors)
    plt.title(f"Unemployment rate by state/territory ({latest['date'].iloc[0].strftime('%b %Y')})")
    plt.xlabel("Unemployment rate (%)")
    plt.tight_layout()
    plt.savefig(IMAGE_DIR / "02_regional_breakdown.png", dpi=150)
    plt.close()

    print(f"Saved charts to {IMAGE_DIR}")


if __name__ == "__main__":
    main()
