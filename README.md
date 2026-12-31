# US Power Tracker

A Streamlit app built on 23 months of federal power plant data. It has four pages:

1. **Do projects open on time?** Follows 197 western solar and battery units that were due by November 2025. 26% opened by the month promised, and 82% within 12 months.
2. **Power near a site.** Pick a location and see the power running, planned and closing around it. Useful for thinking about where a data center could go.
3. **What's planned.** Every planned generator in the US, by fuel, developer and year.
4. **Growth and closings.** Solar and battery growth by month, and which plants have a closing date.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

Run the tests with `pip install pytest`, then `pytest`.

## Data

The files in `data/` come from [EIA Form 860M](https://www.eia.gov/electricity/data/eia860m/), January 2025 to November 2026.

- A unit is one generator. A project can have several.
- On the delay page, canceled and still-waiting units count as not open.
- "Running" leaves out plants EIA lists as out of service.
- MW is rated capacity, not actual output.
- The data has no grid connection limits, contracts, prices, data centers or reasons for delays.
- EIA calls the data preliminary.

Built with Claude.
