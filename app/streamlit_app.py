"""NSW Labour Market Dashboard — interactive Streamlit app."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "nsw_labour_dashboard.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        st.error(
            "Dashboard data not found. Run:\n\n"
            "`py -3.11 scripts/get_data.py`\n"
            "`py -3.11 scripts/prepare_data.py`"
        )
        st.stop()
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    return df


def main() -> None:
    st.set_page_config(
        page_title="NSW Labour Market Dashboard",
        page_icon="📊",
        layout="wide",
    )
    st.title("NSW Labour Market Dashboard")
    st.caption(
        "Unemployment rate by state and territory — Australian Bureau of Statistics "
        "(Labour Force, Australia, Table 10). NSW highlighted against national and interstate benchmarks."
    )

    df = load_data()
    latest_date = df["date"].max()
    latest = df[df["date"] == latest_date]

    min_date = df["date"].min().date()
    max_date = latest_date.date()

    col_filter1, col_filter2, col_filter3 = st.columns(3)
    with col_filter1:
        region_groups = st.multiselect(
            "Region group",
            options=sorted(df["region_group"].unique()),
            default=sorted(df["region_group"].unique()),
        )
    with col_filter2:
        regions = st.multiselect(
            "SA4 region",
            options=sorted(df["region"].unique()),
            default=sorted(df["region"].unique()),
        )
    with col_filter3:
        date_range = st.slider(
            "Date range",
            min_value=min_date,
            max_value=max_date,
            value=(min_date, max_date),
        )

    filtered = df[
        df["region_group"].isin(region_groups)
        & df["region"].isin(regions)
        & (df["date"].dt.date >= date_range[0])
        & (df["date"].dt.date <= date_range[1])
    ]

    latest_filtered = filtered[filtered["date"] == filtered["date"].max()]
    nsw_rate = latest_filtered.loc[latest_filtered["region"] == "New South Wales", "unemployment_rate"]
    nsw_val = float(nsw_rate.iloc[0]) if len(nsw_rate) else None
    if len(latest_filtered[latest_filtered["region"] == "Australia"]):
        benchmark_val = float(
            latest_filtered.loc[latest_filtered["region"] == "Australia", "unemployment_rate"].iloc[0]
        )
        benchmark_label = "National unemployment"
    else:
        benchmark_val = float(latest_filtered["unemployment_rate"].mean())
        benchmark_label = "Avg (states & territories)"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("NSW unemployment", f"{nsw_val:.1f}%" if nsw_val is not None else "—")
    k2.metric(benchmark_label, f"{benchmark_val:.1f}%" if benchmark_val is not None else "—")
    k3.metric(
        "NSW vs benchmark",
        f"{nsw_val - benchmark_val:+.1f} pp"
        if nsw_val is not None and benchmark_val is not None
        else "—",
    )
    k4.metric("States shown", str(filtered["region"].nunique()))

    st.subheader("Unemployment trend over time")
    trend = (
        filtered.groupby(["date", "region_group"], as_index=False)["unemployment_rate"]
        .mean()
        .sort_values("date")
    )
    fig_trend = px.line(
        trend,
        x="date",
        y="unemployment_rate",
        color="region_group",
        markers=False,
        labels={"unemployment_rate": "Unemployment rate (%)", "date": "Month"},
    )
    fig_trend.update_layout(hovermode="x unified", yaxis_ticksuffix="%")
    st.plotly_chart(fig_trend, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Latest rate by state/territory")
        bar = latest_filtered.sort_values("unemployment_rate", ascending=True)
        fig_bar = px.bar(
            bar,
            x="unemployment_rate",
            y="region",
            orientation="h",
            color="region_group",
            labels={"unemployment_rate": "Unemployment rate (%)", "region": "State / territory"},
        )
        fig_bar.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_bar, use_container_width=True)

    with right:
        st.subheader("NSW vs benchmark trend")
        if "Australia" in filtered["region"].values:
            compare_regions = ["New South Wales", "Australia"]
            rename = {"New South Wales": "NSW", "Australia": "Australia (national)"}
        else:
            avg = (
                filtered.groupby("date", as_index=False)["unemployment_rate"]
                .mean()
                .assign(region="Average (states & territories)")
            )
            compare = pd.concat(
                [
                    filtered[filtered["region"] == "New South Wales"].assign(region="NSW"),
                    avg,
                ],
                ignore_index=True,
            )
            fig_compare = px.line(
                compare.sort_values("date"),
                x="date",
                y="unemployment_rate",
                color="region",
                labels={"unemployment_rate": "Unemployment rate (%)", "date": "Month"},
            )
            st.plotly_chart(fig_compare, use_container_width=True)
            compare_regions = None
        if compare_regions:
            compare = filtered[filtered["region"].isin(compare_regions)].copy()
            compare["region"] = compare["region"].replace(rename)
            fig_compare = px.line(
                compare.sort_values("date"),
                x="date",
                y="unemployment_rate",
                color="region",
                labels={"unemployment_rate": "Unemployment rate (%)", "date": "Month"},
            )
            st.plotly_chart(fig_compare, use_container_width=True)

    st.subheader("Data table")
    st.dataframe(
        filtered.sort_values(["date", "region"], ascending=[False, True]),
        use_container_width=True,
        hide_index=True,
    )


if __name__ == "__main__":
    main()
