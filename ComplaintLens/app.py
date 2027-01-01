"""Consumer Financial Complaint Analysis."""

import json
import streamlit as st
import pandas as pd

from src.data_loader import ROOT, RAW, load
from src.preprocessing import clean, window
from src import (
    charts,
    complaint_analysis as a,
    response_analysis as b,
    text_analysis as c,
)

NAME = "ComplaintLens"
TAG = "Understand the patterns behind consumer complaints."
pages = [
    "Overview",
    "Product Analysis",
    "Complaint Explorer",
    "Response Analysis",
    "Text Insights",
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
    "[Consumer Financial Protection Bureau · Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)  ·  Retrieved "
    + metadata["retrieved_utc"]
)
if page == pages[-1]:
    left, right = st.columns([3, 2])
    with left:
        st.image(str(assets / "icons/source.svg"), width=30)
        st.header(page)
        st.markdown(
            "CFPB [narrative archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/), January and February 2026 ZIP. Keep the first record then every 40th record in export order. CSV quoting is serialized again without changing field values."
        )
        st.write(
            "Volumes lack customer population denominators. Reports are self-selected and unverified. The archive snapshot and row order affect the sample. Never infer company quality, identify consumers or reconstruct redactions. This analysis offers no financial advice."
        )
        st.markdown(
            "CFPB permits public use and analysis of published data. No separate license is asserted here. Keep narrative text out of screenshots and reports."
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
choose("Product", "Product")
choose("Company", "Company")
choose("Submitted via", "Submission channel")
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
    selected = raw.loc[d.index]
    st.write(f"{len(selected):,} rows × {len(selected.columns)} source columns")
    st.dataframe(
        selected.drop(
            columns=["Consumer complaint narrative", "ZIP code", "Tags"]
        ).assign(Parsed=d.date.to_numpy()),
        hide_index=True,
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
    st.divider()
    left, right = st.columns([2, 5])
    with left:
        metrics(1)
    right.image(hero, width="stretch")
    st.caption(
        "Complaint counts have no customer base denominator. They cannot rank company performance."
    )
elif page == pages[1]:
    charts.series(a.products(d), "Product", horizontal=True)
    charts.series(d.Issue.value_counts().head(10), "Issue", horizontal=True)
    charts.series(
        d.date.dt.strftime("%Y-%m").value_counts().sort_index(), "Month received"
    )
elif page == pages[2]:
    inspect()
    charts.series(d["Submitted via"].value_counts(), "Channel")
    charts.series(d.State.value_counts(), "State or territory")
elif page == pages[3]:
    rate, base = b.timely(d)
    st.metric(f"Timely · {base:,} known replies", f"{rate:.2f}%" if base else "Unknown")
    charts.series(d["Timely response?"].value_counts(dropna=False), "Timely")
    charts.series(
        d["Company response to consumer"].value_counts(),
        "Company response",
        horizontal=True,
    )
elif page == pages[4]:
    from wordcloud import WordCloud

    st.caption(
        "Lowercase words of at least three letters. Redaction runs, numbers and stop words excluded. Counts include repeated words."
    )
    available = d["Consumer complaint narrative"].count()
    st.write(f"{available:,} of {len(d):,} records have narrative text.")
    with st.spinner("Counting public terms"):
        counts = c.frequencies(d)
    if counts:
        charts.series(pd.Series(dict(counts.most_common(12))), "Word", "Occurrences")
        cloud = WordCloud(
            width=1100,
            height=450,
            background_color="white",
            colormap="cividis",
            random_state=7,
        ).generate_from_frequencies(counts)
        st.image(cloud.to_array(), width="stretch")
    else:
        st.info("No usable public terms in this selection.")
