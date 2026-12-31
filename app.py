"""US power tracker. Data: U.S. EIA, Form EIA-860M. Run with: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="US power tracker", page_icon=":material/bolt:", layout="wide")
st.navigation(
    [
        st.Page("pages/delays.py", title="Do projects open on time?", icon=":material/schedule:", default=True),
        st.Page("pages/nearby.py", title="Power near a site", icon=":material/location_on:"),
        st.Page("pages/planned.py", title="What's planned", icon=":material/construction:"),
        st.Page("pages/growth.py", title="Growth and closings", icon=":material/trending_up:"),
    ],
    position="top",
).run()
st.caption(
    "Data: U.S. EIA, Form EIA-860M, January 2025 to November 2026. Preliminary and subject to revision. "
    "MW is the most a plant is rated to produce, not what it makes on a normal day. Built with Claude."
)
