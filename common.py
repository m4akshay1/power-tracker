"""Shared data loading, math and chart style."""
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"
SUN, SKY, CORAL, SOFT, DIM = "#ffd447", "#5db8ea", "#f2795c", "#b9d2d4", "#2b5860"
STAGES = {"Running": SKY, "Planned": SUN, "Closing": CORAL}


@st.cache_data
def load(name, dates=()):
    return pd.read_csv(DATA / f"{name}.csv", parse_dates=list(dates))


def miles(lat, lon, lats, lons):
    """Straight-line miles from one point to many (haversine formula)."""
    lat, lon, lats, lons = map(np.radians, (lat, lon, lats, lons))
    h = np.sin((lats - lat) / 2) ** 2 + np.cos(lat) * np.cos(lats) * np.sin((lons - lon) / 2) ** 2
    return 3958.8 * 2 * np.arcsin(np.sqrt(h))


def style(chart, height):
    """One look for every chart: no box, no axis lines, soft labels."""
    return (
        chart.properties(height=height)
        .configure_view(stroke=None)
        .configure_axis(labelColor=SOFT, titleColor=SOFT, labelFontSize=14, titleFontSize=14, domain=False, ticks=False, grid=False, labelPadding=8, titlePadding=12, labelLimit=240)
        .configure_legend(labelColor="#ffffff", labelFontSize=14, symbolType="circle", symbolSize=140, orient="top", title=None)
    )


def ranked_bars(data, name, color=SUN):
    """Horizontal bars of total MW, biggest first, with the number at the end."""
    totals = data.groupby(name, as_index=False)["mw"].sum().nlargest(10, "mw")
    base = alt.Chart(totals).encode(
        y=alt.Y(f"{name}:N", sort="-x", title=None),
        x=alt.X("mw:Q", axis=None, scale=alt.Scale(domain=[0, totals["mw"].max() * 1.2])),
        tooltip=[alt.Tooltip(f"{name}:N", title=name.title()), alt.Tooltip("mw:Q", title="MW", format=",.0f")],
    )
    bars = base.mark_bar(color=color, cornerRadiusEnd=5, height=22)
    text = base.mark_text(align="left", dx=8, fontSize=14, color="#ffffff").encode(text=alt.Text("mw:Q", format=",.0f"))
    return style(bars + text, 36 * len(totals) + 10)
