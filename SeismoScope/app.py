"""Global Earthquake Pattern Analysis."""

import json
import streamlit as st
import pandas as pd
import plotly.express as px
from src.data_loader import ROOT, RAW, load
from src.preprocessing import clean, window
from src import (
    charts,
    magnitude_analysis as a,
    temporal_analysis as b,
    earthquake_map as c,
)

NAME = "SeismoScope"
TAG = "Explore the changing patterns beneath our planet."
pages = [
    "Overview",
    "Earthquake Explorer",
    "Global Map",
    "Magnitude Analysis",
    "Historical Trends",
    "Data Sources",
]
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
    "[USGS Earthquake Catalog](https://earthquake.usgs.gov/earthquakes/search/)  ·  Retrieved "
    + metadata["retrieved_utc"]
)
if page == pages[-1]:
    left, right = st.columns([3, 2])
    with left:
        st.image(str(assets / "icons/source.svg"), width=30)
        st.header(page)
        st.markdown(
            "Global USGS FDSN CSV, earthquakes only, UTC calendar year 2023, magnitude ≥ 4.5. All matching events returned by the query."
        )
        st.write(
            "Monitoring density varies by region. Magnitude types differ and uncertainties vary. Historical counts provide neither forecasts nor alerts. Negative depths can reflect reference levels."
        )
        st.markdown(
            "[USGS copyright guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits). US federal works generally fall in the public domain in the US. Retain credits for contributing networks."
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
if d.mag.nunique() > 1:
    lo, hi = float(d.mag.min()), float(d.mag.max())
    bounds = st.sidebar.slider("Magnitude", lo, hi, (lo, hi), step=0.01)
    if bounds != (lo, hi):
        d = a.magnitude_range(d, *bounds)
st.sidebar.caption("Unknown magnitudes stay in the unrestricted view.")
if d.empty:

    st.info("No matches. Clear filters or widen the period.")
    st.stop()
if d.date.isna().all():
    st.warning("No valid timestamps in selection. Check source data.")
    st.stop()
st.caption(
    f"{len(d):,} selected · {d.date.min():%d %b %Y} – {d.date.max():%d %b %Y}  UTC · {d.date.isna().sum()} unparsed"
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
    st.title(NAME)
    st.write(TAG)
    metrics(4)
    st.image(hero, width="stretch", caption="Concept art · historical catalogue only")
    st.info(
        "Event reports are historical. This view provides no forecasts or emergency alerts."
    )
elif page == pages[1]:
    event = st.selectbox("Event ID", d.id.dropna().unique())
    st.dataframe(d.loc[d.id == event].T.astype(str))
    inspect()

elif page == pages[2]:
    from streamlit_folium import st_folium
    from src.preprocessing import validate_coordinates

    validated = validate_coordinates(d)

    valid_count = int(validated["coordinate_valid"].sum())
    invalid_count = len(validated) - valid_count

    left, right = st.columns(2)
    left.metric("Valid coordinates", f"{valid_count:,}")
    right.metric("Invalid coordinates", f"{invalid_count:,}")

    if invalid_count:
        with st.expander("View invalid coordinate records"):
            invalid = validated.loc[
                ~validated["coordinate_valid"],
                ["id", "latitude", "longitude", "coordinate_issue"],
            ]
            st.dataframe(invalid, hide_index=True)

    points = c.points(d).sort_values("date", ascending=False)

    if points.empty:
        st.info("No valid coordinates available for mapping.")
        st.stop()

    batch = st.number_input(
        "Map page · 500 events per page, newest first",
        1,
        (len(points) + 499) // 500,
        1,
    )

    chunk = points.iloc[(batch - 1) * 500 : batch * 500]

    st.caption(
        "Larger circles indicate higher magnitude. Cyan <5 · yellow 5 to <6 · orange ≥6 · gray unknown. Coordinates below remain available offline."
    )

    st_folium(
        c.build(chunk),
        height=520,
        use_container_width=True,
        returned_objects=[],
    )

    st.dataframe(
        chunk[["id", "date", "latitude", "longitude", "depth", "mag"]]
    )

elif page == pages[4]:
    months = b.monthly(d)
    charts.series(months.Events, "Month (UTC)", "Events")
    charts.series(months.Mean, "Month (UTC)", "Mean magnitude", line=True)
