"""How fast solar and batteries are growing, and what is shutting down."""
import altair as alt
import streamlit as st

from common import CORAL, SKY, SUN, load, ranked_bars, style

growth, closing = load("growth", ["month"]), load("closing")

st.title("What's growing and what's closing")
states = st.multiselect("State", sorted(growth["state"].unique()), placeholder="All states")
if states:
    growth, closing = growth[growth["state"].isin(states)], closing[closing["state"].isin(states)]

lines = growth.groupby(["month", "fuel"], as_index=False)["mw"].sum()
first, last = lines["month"].min(), lines["month"].max()


def change(fuel):
    """MW running in the latest month, and growth since the first month."""
    data = lines[lines["fuel"] == fuel].set_index("month")["mw"]
    now, then = data.get(last, 0), data.get(first, 0)
    return f"{now:,.0f} MW", (f"{now / then - 1:+.0%} since January 2025" if then else None)


a, b, c = st.columns(3)
for box, fuel in ((a, "Solar"), (b, "Battery")):
    value, delta = change(fuel)
    box.metric(f"{fuel} running", value, delta)
c.metric("Has a closing date", f"{closing['mw'].sum():,.0f} MW")

st.subheader("Solar and battery power running, by month")
st.altair_chart(
    style(
        alt.Chart(lines)
        .mark_line(strokeWidth=4, point=alt.OverlayMarkDef(size=45, filled=True))
        .encode(
            x=alt.X("month:T", title=None, axis=alt.Axis(format="%b %Y", tickCount=6)),
            y=alt.Y("mw:Q", title="MW", axis=alt.Axis(format=",.0f", tickCount=4, grid=True, gridColor="#17434b")),
            color=alt.Color("fuel:N", scale=alt.Scale(domain=["Solar", "Battery"], range=[SUN, SKY])),
            tooltip=[alt.Tooltip("month:T", title="Month", format="%b %Y"), alt.Tooltip("fuel:N", title="Type"), alt.Tooltip("mw:Q", title="MW", format=",.0f")],
        ),
        320,
    )
)

if closing.empty:
    st.info("No plants here have a closing date in the file.")
    st.stop()
left, right = st.columns(2)
with left:
    st.subheader("What's closing, by fuel")
    st.altair_chart(ranked_bars(closing, "fuel", CORAL))
with right:
    st.subheader("Closing by year, through 2035")
    years = closing[closing["year"] <= 2035].groupby("year", as_index=False)["mw"].sum()
    st.altair_chart(
        style(
            alt.Chart(years)
            .mark_bar(color=CORAL, cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("year:O", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("mw:Q", title="MW", axis=alt.Axis(format=",.0f", tickCount=4, grid=True, gridColor="#17434b")),
                tooltip=[alt.Tooltip("year:O", title="Year"), alt.Tooltip("mw:Q", title="MW", format=",.0f")],
            ),
            300,
        )
    )
st.info("Closing dates are plans and can change. Plants without a reported date aren't counted.")
