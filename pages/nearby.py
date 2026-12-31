"""Pick a spot. See the power that is running, planned and closing around it."""
from math import log2

import altair as alt
import pydeck as pdk
import streamlit as st

from common import STAGES, load, miles, style

plants = load("plants")

st.title("If you built a data center here, what power is nearby?")
st.write("Pick a power plant or enter a location, then set how far to look.")

left, right = st.columns([2, 1])
how = left.radio("Start from", ["A power plant", "Coordinates"], horizontal=True)
radius = right.slider("Miles around it", 10, 150, 50, step=5)

if how == "A power plant":
    big = plants[(plants["stage"] != "Closing") & (plants["mw"] >= 100)].drop_duplicates(["plant", "state"]).sort_values("plant")
    names = (big["plant"] + ", " + big["state"]).tolist()
    start = "Harquahala 2, AZ"
    choice = st.selectbox("Plant (type to search)", names, index=names.index(start) if start in names else 0)
    spot = big.iloc[names.index(choice)]
    lat, lon = spot["lat"], spot["lon"]
else:
    a, b = st.columns(2)
    lat = a.number_input("Latitude", 18.0, 72.0, 40.76, format="%.4f")
    lon = b.number_input("Longitude", -172.0, -66.0, -111.89, format="%.4f")

near = plants.assign(miles=miles(lat, lon, plants["lat"], plants["lon"]))
near = near[near["miles"] <= radius]
if near.empty:
    st.info("No power plants within that distance. Try a bigger circle.")
    st.stop()

totals = near.groupby("stage")["mw"].sum()
a, b, c = st.columns(3)
a.metric("Running now", f"{totals.get('Running', 0):,.0f} MW")
b.metric("Planned", f"{totals.get('Planned', 0):,.0f} MW")
c.metric("Running, with a closing date", f"{totals.get('Closing', 0):,.0f} MW")

colors = {name: [int(value[i : i + 2], 16) for i in (1, 3, 5)] + [190] for name, value in STAGES.items()}
dots = near.assign(color=near["stage"].map(colors), size=near["mw"].clip(lower=5) ** 0.5 * 110, label=near["mw"].map("{:,.0f}".format))
st.pydeck_chart(
    pdk.Deck(
        initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=13.3 - log2(radius)),
        layers=[
            pdk.Layer("ScatterplotLayer", data=[{"lat": lat, "lon": lon}], get_position="[lon, lat]", get_radius=radius * 1609.34, filled=False, stroked=True, get_line_color=[255, 255, 255, 150], line_width_min_pixels=1),
            pdk.Layer("ScatterplotLayer", data=dots[["lon", "lat", "color", "size", "label", "plant", "fuel", "stage"]], get_position="[lon, lat]", get_radius="size", radius_min_pixels=4, get_fill_color="color", pickable=True),
        ],
        tooltip={"text": "{plant}\n{label} MW, {fuel}\n{stage}"},
    ),
    height=460,
)

st.subheader("By fuel")
fuels = near.groupby(["fuel", "stage"], as_index=False)["mw"].sum()
order = near[near["stage"] != "Closing"].groupby("fuel")["mw"].sum().sort_values(ascending=False).index.tolist()
st.altair_chart(
    style(
        alt.Chart(fuels)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
        .encode(
            x=alt.X("fuel:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("stage:N", sort=list(STAGES)),
            y=alt.Y("mw:Q", title="MW", axis=alt.Axis(format=",.0f", tickCount=4, grid=True, gridColor="#17434b")),
            color=alt.Color("stage:N", scale=alt.Scale(domain=list(STAGES), range=list(STAGES.values()))),
            tooltip=[alt.Tooltip("fuel:N", title="Fuel"), alt.Tooltip("stage:N", title="Stage"), alt.Tooltip("mw:Q", title="MW", format=",.0f")],
        ),
        300,
    )
)
st.info("Nearby doesn't mean available. This data has no grid connection limits, power contracts, prices or data centers.")

st.subheader("Biggest planned projects nearby")
st.dataframe(
    near[near["stage"] == "Planned"].nlargest(25, "mw")[["plant", "owner", "state", "fuel", "mw", "year", "miles"]],
    hide_index=True,
    column_config={
        "plant": "Plant", "owner": "Owner", "state": "State", "fuel": "Fuel",
        "mw": st.column_config.NumberColumn("MW", format="%.1f"),
        "year": st.column_config.NumberColumn("Planned start", format="%d"),
        "miles": st.column_config.NumberColumn("Miles away", format="%.0f"),
    },
)
