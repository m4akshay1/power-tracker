"""Everything planned in the US: what kind, when, and by whom."""
import altair as alt
import streamlit as st

from common import DIM, SUN, load, ranked_bars, style

planned = load("planned")

st.title("What's planned")
st.write("Every planned generator in the November 2026 federal file, all fuels and all states.")

a, b = st.columns(2)
states = a.multiselect("State", sorted(planned["state"].unique()), placeholder="All states")
fuels = b.multiselect("Fuel", sorted(planned["fuel"].unique()), placeholder="All fuels")
view = planned
if states:
    view = view[view["state"].isin(states)]
if fuels:
    view = view[view["fuel"].isin(fuels)]
if view.empty:
    st.info("Nothing planned matches those filters.")
    st.stop()

total, started = view["mw"].sum(), view.loc[view["started"] == "Yes", "mw"].sum()
a, b, c = st.columns(3)
a.metric("Planned", f"{total:,.0f} MW")
b.metric("Under construction or built", f"{started / total:.0%}")
c.metric("Generators", f"{len(view):,}")

left, right = st.columns(2)
with left:
    st.subheader("By fuel")
    st.altair_chart(ranked_bars(view, "fuel"))
with right:
    st.subheader("Biggest developers")
    st.altair_chart(ranked_bars(view, "owner"))

st.subheader("When it's supposed to open")
years = view.assign(stage=view["started"].map({"Yes": "Under construction or built", "No": "Not started"})).groupby(["year", "stage"], as_index=False)["mw"].sum()
st.altair_chart(
    style(
        alt.Chart(years)
        .mark_bar()
        .encode(
            x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("mw:Q", title="MW", axis=alt.Axis(format=",.0f", tickCount=4, grid=True, gridColor="#17434b")),
            color=alt.Color("stage:N", scale=alt.Scale(domain=["Under construction or built", "Not started"], range=[SUN, DIM])),
            order=alt.Order("stage:N", sort="descending"),
            tooltip=[alt.Tooltip("year:O", title="Year"), alt.Tooltip("stage:N", title="Stage"), alt.Tooltip("mw:Q", title="MW", format=",.0f")],
        ),
        320,
    )
)
st.info("These are the dates developers gave. The first page shows how often those dates slip. Owner names are as filed, so one company can appear under several names.")
