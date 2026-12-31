"""Household Electricity Consumption Analysis."""

import json
import streamlit as st
import pandas as pd
import plotly.express as px
from src.data_loader import ROOT, RAW, load
from src.preprocessing import clean, window
from src import charts, energy_analysis as a, time_series as b, sub_metering as c, load_duration_analysis as ld

NAME = "PowerPulse"
TAG = "Understand the energy behind everyday life."
pages = ["Overview", "Consumption Trends", "Sub-Metering", "Load Duration", "Dataset Explorer", "About"]
assets = ROOT / "assets"
hero = str(assets / "images/hero.webp")
st.set_page_config(
    page_title=NAME, page_icon=str(assets / "favicon.png"), layout="wide"
)
st.html(assets / "style.css")
st.sidebar.image(str(assets / "logo.svg"), width=48)
st.sidebar.header(NAME)
page = st.sidebar.radio("Workspace", pages, label_visibility="collapsed")
st.sidebar.divider()


@st.cache_data(show_spinner="Reading historical records…")
def read(version):
    source = load()
    return source, clean(source)


try:
    raw, d = read(RAW.stat().st_mtime_ns)
    dictionary = pd.read_csv(
        ROOT / "data/metadata/fields.csv", index_col=0, keep_default_na=False
    )
    metadata = json.loads((ROOT / "data/metadata/snapshot.json").read_text())
except (ValueError, OSError) as error:
    st.error(
        f"Cannot read snapshot. {error}. Check data/metadata and data/raw. Run python download_data.py for absent data."
    )
    st.stop()

st.caption(
    "[Individual Household Electric Power Consumption · Hébrail & Bérard (2006), UCI](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)  ·  Retrieved "
    + metadata["retrieved_utc"]
)
if page == pages[-1]:
    left, right = st.columns([3, 2])
    with left:
        st.image(str(assets / "icons/source.svg"), width=30)
        st.header(page)
        st.markdown(
            "First 129,600 consecutive minute rows from the semicolon text file in the UCI ZIP. This spans 90 days from a mid-day start, with partial first and last calendar days."
        )
        st.write(
            "One household in France cannot represent a population. Gaps reduce measured energy. Clock labels are taken as given without daylight saving adjustments. Meter channels cover only some circuits."
        )
        st.markdown(
            "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [DOI](https://doi.org/10.24432/C58K54). Continuous excerpt of the original measurements."
        )
    right.image(
        str(assets / "images/context.webp"),
        caption="Conceptual artwork · illustrative only",
    )
    st.dataframe(dictionary)
    st.stop()

if d.date.notna().any():
    lo, hi = d.date.min().date(), d.date.max().date()
    bounds = st.sidebar.date_input(
        "Calendar range", (lo, hi), min_value=lo, max_value=hi
    )
    if len(bounds) != 2:
        st.info("Select both dates.")
        st.stop()
    if bounds != (lo, hi):
        d = window(d, *bounds)

if d.empty:

    st.info("No matches. Clear filters or widen the period.")
    st.stop()
if d.date.isna().all():
    st.warning("No valid timestamps in selection. Check source data.")
    st.stop()
st.caption(
    f"{len(d):,} selected · {d.date.min():%d %b %Y} – {d.date.max():%d %b %Y}   · {d.date.isna().sum()} unparsed"
)


def metrics(count):
    cols = st.columns(count)
    for j, (label, value) in enumerate(a.summary(d).items()):
        formatted = (
            "—"
            if pd.isna(value)
            else f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"
        )
        cols[j % count].metric(label, formatted)


def inspect():
    selected = raw.loc[d.row_id.astype(int)]
    st.write(f"{len(selected):,} rows × {len(selected.columns)} source columns")
    st.dataframe(
        selected.drop(columns=[]).assign(Parsed=d.date.to_numpy()), hide_index=True
    )
    missing = selected.replace(["", "?", "None", "null"], pd.NA).isna().sum()
    st.subheader("Field guide · selected rows")
    st.dataframe(
        dictionary.assign(
            Storage=selected.dtypes.astype(str),
            Missing=missing,
            Percent=(100 * missing / len(selected)).round(2),
        )
    )


if page != pages[0]:
    st.header(page)
if page == pages[0]:
    left, right = st.columns([1, 1])
    with left:
        st.title(NAME)
        st.write(TAG)
        metrics(2)
    right.image(hero, width="stretch")
    v = b.unique_minutes(d)
    if len(v):
        span = int((v.index.max() - v.index.min()).total_seconds() / 60) + 1
        observed = v.Global_active_power.count()
        st.progress(
            float(observed / span),
            text=f"{observed:,} / {span:,} minutes with active power between first and last timestamps",
        )
        st.caption(
            f"{len(d)-len(v)} invalid or repeated timestamps excluded. Historical readings only."
        )
elif page == pages[1]:
    freq = st.radio("Interval", ["Daily", "Hourly"], horizontal=True)
    table = b.totals(d, "D" if freq == "Daily" else "h")
    st.caption(
        "Coverage compares valid minutes with full clock bins, including boundary days. No gap filling."
    )
    charts.series(table["Energy (kWh)"], "Interval start", "Energy (kWh)", line=True)
    st.dataframe(table)
elif page == pages[2]:
    st.caption("1 · Kitchen     2 · Laundry     3 · Water heater and air conditioning")
    charts.series(c.meter_totals(d), "Channel", "Observed kWh")
    readings = c.channels(d)
    daily = readings.resample("D").sum(min_count=1) / 1000
    charts.show(
        px.line(
            daily,
            labels={"value": "Measured kWh", "date": "Day", "variable": "Channel"},
            markers=True,
        )
    )
    st.write("Minute readings in Wh")
    st.dataframe(readings.describe())
elif page == pages[3]:
    st.caption(
        "Readings are sorted from highest to lowest. The horizontal position shows the share of valid observed minutes at or above each rank."
    )
    power = b.unique_minutes(d).Global_active_power
    curve = ld.load_duration_curve(power)
    summary = ld.demand_summary(power)
    metric_cols = st.columns(4)
    for col, label in zip(
        metric_cols,
        ["Peak demand (kW)", "Average demand (kW)", "Minimum demand (kW)", "Valid readings"],
    ):
        value = summary[label]
        col.metric(label, "—" if pd.isna(value) else f"{value:,.2f}")
    if curve.empty:
        st.info("No valid active-power observations for this selection.")
    else:
        fig = px.line(
            curve,
            x="Duration (%)",
            y="Active power (kW)",
            title="Load Duration Curve",
            labels={"Duration (%)": "Share of observed minutes (%)"},
        )
        fig.update_yaxes(rangemode="tozero")
        charts.show(fig)
        thresholds = pd.DataFrame(
            [
                {"Demand threshold (kW)": threshold, "Observed duration (%)": summary[f"Duration ≥ {threshold:g} kW (%)"]}
                for threshold in ld.DEFAULT_THRESHOLDS
            ]
        )
        st.subheader("Time spent at or above demand thresholds")
        st.dataframe(thresholds, hide_index=True, width="stretch")
    st.caption(
        "Duration is calculated from valid, unique minute readings only. Missing minutes are not imputed; percentages use the number of valid observations as the denominator."
    )
elif page == pages[4]:
    inspect()
    st.dataframe(d.select_dtypes("number").describe())
