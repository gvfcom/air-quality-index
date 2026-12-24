# Air Quality Index Dashboard

[![CI](https://github.com/gvfcom/air-quality-index/actions/workflows/ci.yml/badge.svg)](https://github.com/gvfcom/air-quality-index/actions/workflows/ci.yml)

A Streamlit app that turns a CSV file of air quality readings into an interactive chart. It compares cities over time and shows which readings were unhealthy.

![Dashboard comparing air quality in Chicago, Los Angeles and New York](aqi-cover.png)

## Run it

Requires Python 3.10 or later.

```bash
git clone https://github.com/gvfcom/air-quality-index.git
cd air-quality-index
pip install -r requirements.txt
streamlit run aqi.py
```

The app opens with sample data, so there is something to explore right away.

## Features

- **Upload your own data** as a CSV file with three columns:

  | City | Date | AQI |
  |---|---|---|
  | New York | 2022-01-01 | 42 |

- **Compare cities** by picking them from a list. The chart and the summary follow the selection.
- **See what a number means.** Colored bands mark the [US EPA categories](https://www.airnow.gov/aqi/aqi-basics/), from Good to Hazardous.
- **Find the worst day** for each city in the summary table.
- **Get a useful error** when a file has a problem. The message names the missing column or the row to fix.

## How it works

Everything is in [`aqi.py`](aqi.py). Loading, summarizing and plotting are plain functions, separate from the interface, so each can be tested without a browser:

```mermaid
flowchart LR
    F[CSV file] --> L[load_data<br>validate and sort] --> C[City filter]
    C --> P[build_figure<br>Plotly chart]
    C --> S[summarize<br>pandas table]
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover unusable files, the category limits, the summary, and the running app. GitHub Actions runs them on every pull request.

The sample file `aqi.csv` is there to demonstrate the app.
