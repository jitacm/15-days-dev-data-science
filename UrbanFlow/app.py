"""Urban Mobility and Bicycle Sharing Analysis."""


import json
import streamlit as st
import pandas as pd

from src.data_loader import ROOT, RAW, load
from src.preprocessing import clean, window
from src import (
    charts,
    trip_analysis as a,
    station_analysis as b,
    map_visualization as c,
)

NAME = "UrbanFlow"
TAG = "Understand how a city moves."
pages = ["Overview", "Trip Explorer", "Travel Patterns", "Station Map", "About Dataset"]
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
    "[Citi Bike NYC Trip Histories · Lyft Bikes and Scooters, LLC](https://citibikenyc.com/system-data)  ·  Retrieved "
    + metadata["retrieved_utc"]
)
if page == pages[-1]:
    left, right = st.columns([3, 2])
    with left:
        st.image(str(assets / "icons/source.svg"), width=30)
        st.header(page)
        st.markdown(
            "NYC May 2025 monthly ZIP. Read each CSV in filename order, keeping row 1 and every 60th row thereafter in each part. Preserve the header and original records."
        )
        st.write(
            "Departures reflect sampled ride starts, never dock inventory. Ordering can bias systematic samples. A station name can span multiple docks. Clock times are local and have no timezone offset."
        )
        st.markdown(
            "[Citi Bike Data Sharing Policy](https://citibikenyc.com/data-sharing-policy). Included as source material for this noncommercial educational analysis only. Standalone redistribution is restricted. No endorsement is implied."
        )
    right.image(
        str(assets / "images/context.webp"),
        caption="Conceptual artwork · illustrative only",
    )
    st.dataframe(dictionary)
    st.stop()


def choose(key, label):
    options = st.sidebar.multiselect(label, sorted(d[key].dropna().unique().tolist()))
    if options:
        d.drop(index=d.index[~d[key].isin(options)], inplace=True)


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
choose("member_casual", "Membership")
if d.empty:

    st.info("No matches. Clear filters or widen the period.")
    st.stop()
if d.date.isna().all():
    st.warning("No valid timestamps in selection. Check source data.")
    st.stop()
st.caption(
    f"{len(d):,} selected · {d.date.min():%d %b %Y} – {d.date.max():%d %b %Y}   · {d.date.isna().sum()} unparsed"
)
st.caption(" · ".join(f"{k} {v:,}" for k, v in d.status.value_counts().items()))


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
    selected = raw.loc[d.index]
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
    left, right = st.columns([5, 4])
    left.image(hero, width="stretch")
    with right:
        st.title(NAME)
        st.write(TAG)
        metrics(2)
    charts.series(a.memberships(d), "Membership", "Valid trips")
    st.caption("Trip starts measure recorded activity, not bicycle availability.")

    st.divider()
    st.subheader("Geographic Data Quality")
    st.caption(
        "Coordinate quality for the currently selected records. "
        "Missing, non-numeric and out-of-range coordinates are reported separately."
    )

    quality = b.coordinate_quality(raw.loc[d.index])
    start = quality["start"]
    end = quality["end"]

    q1, q2 = st.columns(2)

    with q1:
        st.markdown("**Starting station coordinates**")
        if start["available"]:
            st.metric("Valid coordinate pairs", f'{start["valid"]:,}')
            st.metric("Missing coordinate pairs", f'{start["missing"]:,}')
            st.metric("Non-numeric coordinate pairs", f'{start["non_numeric"]:,}')
            st.metric("Out-of-range coordinate pairs", f'{start["out_of_range"]:,}')
        else:
            st.info("Starting coordinate columns unavailable.")

    with q2:
        st.markdown("**Ending station coordinates**")
        if end["available"]:
            st.metric("Valid coordinate pairs", f'{end["valid"]:,}')
            st.metric("Missing coordinate pairs", f'{end["missing"]:,}')
            st.metric("Non-numeric coordinate pairs", f'{end["non_numeric"]:,}')
            st.metric("Out-of-range coordinate pairs", f'{end["out_of_range"]:,}')
        else:
            st.info("Ending coordinate columns unavailable.")

elif page == pages[1]:
    inspect()
elif page == pages[2]:
    v = a.valid(d)
    left, right = st.columns(2)
    with left:
        charts.series(a.hourly(d), "Start hour", "Valid trips")
    with right:
        charts.series(a.weekdays(d), "Weekday", "Valid trips")
    charts.series(
        b.departures(v).head(10), "Start station", "Departures", horizontal=True
    )
    charts.hist(v.minutes, "Duration (min)")
elif page == pages[3]:
    from streamlit_folium import st_folium

    stations = b.locations(a.valid(d))
    selected = st.multiselect(
        "Starting stations", stations.index.tolist(), default=list(stations.index[:10])
    )
    table = stations.loc[selected]
    st.caption(
        "Blue dots mark observed stations. Select a dot for the sampled departure count. The coordinate table also works offline."
    )
    if len(table):
        st_folium(
            c.build(table), height=480, use_container_width=True, returned_objects=[]
        )
    else:
        st.info("Select a station with valid coordinates.")
    st.dataframe(table)
