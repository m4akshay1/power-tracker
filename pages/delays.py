"""How late do solar and battery projects open? Data: U.S. EIA, Form EIA-860M."""
import altair as alt
import pandas as pd
import streamlit as st

from common import load

SUN, DIM, SOFT, NIGHT = "#ffd447", "#2b5860", "#b9d2d4", "#07282e"

def share_open(units, wait):
    """Units open within `wait` months of the promised month, and that share.

    Units that never opened have a blank months_late. They stay in the total,
    so canceled and still-waiting projects count as not open.
    """
    count = int((units["months_late"] <= wait).sum())
    return count, count / len(units)


units = load("units", ["promised"])

st.title("Only 1 in 4 solar and battery units opened on time")
st.write(
    "These 197 generating units in the western US were due to open by November 2025, "
    "according to the January 2025 federal file. Move the slider to see how many had opened."
)

left, middle, right = st.columns(3)
states = left.multiselect("State", sorted(units["state"].unique()), placeholder="All states")
kinds = middle.multiselect("Type", ["Solar", "Battery"], placeholder="Solar and battery")
wait = right.slider("Months after the promised date", 0, 12, 0)

view = units
if states:
    view = view[view["state"].isin(states)]
if kinds:
    view = view[view["type"].isin(kinds)]
if view.empty:
    st.info("No units match those filters.")
    st.stop()

opened, share = share_open(view, wait)
a, b, c = st.columns(3)
a.metric("Open by then", f"{share:.0%}")
b.metric("Units open", f"{opened} of {len(view)}")
c.metric("Capacity open", f"{view.loc[view['months_late'] <= wait, 'mw'].sum():,.0f} of {view['mw'].sum():,.0f} MW")
if len(view) < 10:
    st.warning("Fewer than 10 units match, so don't read much into this percentage.")

# Chart 1: share of units open after each month of waiting.
st.subheader("Share of units open over time")
curve = pd.DataFrame({"wait": range(13)})
curve["share"] = [share_open(view, n)[1] for n in curve["wait"]]
base = alt.Chart(curve).encode(
    x=alt.X("wait:Q", title="Months after the promised date", scale=alt.Scale(domain=[-0.3, 12.6], nice=False), axis=alt.Axis(values=list(range(13)), format="d", grid=False)),
    y=alt.Y("share:Q", title=None, scale=alt.Scale(domain=[0, 1.08], nice=False), axis=alt.Axis(values=[0, 0.5, 1], format="%", gridColor=DIM, gridDash=[2, 4])),
    tooltip=[alt.Tooltip("wait:Q", title="Months after"), alt.Tooltip("share:Q", title="Open", format=".0%")],
)
fade = alt.Gradient(
    gradient="linear", x1=0, x2=0, y1=1, y2=0,
    stops=[alt.GradientStop(color=NIGHT, offset=0), alt.GradientStop(color="#8c7c3c", offset=1)],
)
point = base.transform_filter(alt.datum.wait == wait)
st.altair_chart(
    (
        base.mark_area(color=fade, interpolate="monotone")
        + base.mark_line(color=SUN, strokeWidth=4, interpolate="monotone")
        + point.mark_circle(color=SUN, size=260, stroke=NIGHT, strokeWidth=3, opacity=1)
        + point.mark_text(dy=-24, fontSize=20, fontWeight="bold", color="#ffffff").encode(text=alt.Text("share:Q", format=".0%"))
    )
    .properties(height=300)
    .configure_view(stroke=None)
    .configure_axis(labelColor=SOFT, titleColor=SOFT, labelFontSize=14, titleFontSize=14, domain=False, ticks=False, labelPadding=8, titlePadding=12)
)

# Chart 2: one bar per month late. Very early, very late and unopened units are grouped.
st.subheader("How late each unit was")
ORDER = ["3+ early", "2 early", "1 early", "On time"] + [str(n) for n in range(1, 13)] + ["13+", "Not yet"]


def bucket(months):
    if pd.isna(months):
        return "Not yet"
    if months <= -3:
        return "3+ early"
    if months < 0:
        return f"{int(-months)} early"
    if months == 0:
        return "On time"
    return "13+" if months > 12 else str(int(months))


counts = (
    view.assign(late=view["months_late"].map(bucket), at_this_point=(view["months_late"] <= wait).map({True: "Open", False: "Not open yet"}))
    .groupby(["late", "at_this_point"], as_index=False)
    .size()
)
bars = alt.Chart(counts).encode(
    x=alt.X("late:N", sort=ORDER, scale=alt.Scale(domain=ORDER, paddingInner=0.25), title="Months late", axis=alt.Axis(labelAngle=0, labelOverlap=True)),
    y=alt.Y("size:Q", axis=None),
    tooltip=[alt.Tooltip("late:N", title="Months late"), alt.Tooltip("size:Q", title="Units"), alt.Tooltip("at_this_point:N", title="At this point")],
)
st.altair_chart(
    (
        bars.mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
            color=alt.Color("at_this_point:N", title=None, scale=alt.Scale(domain=["Open", "Not open yet"], range=[SUN, DIM]), legend=alt.Legend(orient="top"))
        )
        + bars.mark_text(dy=-11, fontSize=14, color="#ffffff").encode(text="size:Q")
    )
    .properties(height=300)
    .configure_view(stroke=None)
    .configure_axis(labelColor=SOFT, titleColor=SOFT, labelFontSize=13, titleFontSize=14, domain=False, ticks=False, labelPadding=8, titlePadding=12)
    .configure_legend(labelColor="#ffffff", labelFontSize=14, symbolType="circle", symbolSize=140)
)

st.subheader("Projects")
st.dataframe(
    view.sort_values("months_late", ascending=False, na_position="first"),
    hide_index=True,
    column_config={
        "project": "Project", "state": "State", "type": "Type",
        "mw": st.column_config.NumberColumn("MW", format="%.1f"),
        "promised": st.column_config.DateColumn("Promised", format="MMM YYYY"),
        "months_late": st.column_config.NumberColumn("Months late", format="%d"),
        "status": "Status in November 2026",
    },
)
st.info("The files don't say why a project was late.")
