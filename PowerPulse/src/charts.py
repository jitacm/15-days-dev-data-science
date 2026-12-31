"""Plotly figures for selected observations."""

import plotly.express as px
import streamlit as st
import pandas as pd


def show(fig):
    fig.update_layout(
        height=360,
        margin=dict(t=55, l=20, r=20, b=35),
        colorway=["#059669", "#84CC16", "#F472B6"],
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, theme=None, width="stretch", config={"displaylogo": False})


def series(values, label, unit="Records", line=False, horizontal=False):
    data = pd.DataFrame(
        {
            label: (
                values.index.fillna("Unknown")
                if not isinstance(values.index, pd.DatetimeIndex)
                else values.index
            ),
            unit: values.to_numpy(),
        }
    )
    if data.empty or data[unit].isna().all():
        st.info("No valid observations for " + label)
    elif horizontal:
        show(
            px.bar(
                data.iloc[::-1],
                y=label,
                x=unit,
                orientation="h",
                title=unit + " by " + label,
            )
        )
    else:
        plot = px.line if line else px.bar
        show(
            plot(
                data,
                x=label,
                y=unit,
                title=unit + " by " + label,
                **({"markers": len(data) < 60} if line else {})
            )
        )


def hist(values, label):
    if values.dropna().empty:
        st.info("No measurements for " + label)
    else:
        fig = px.histogram(
            x=values.dropna(), labels={"x": label}, title=label, nbins=45
        )
        fig.update_yaxes(title="Records")
        show(fig)
