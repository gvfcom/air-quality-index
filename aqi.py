"""Air quality dashboard. Run with: streamlit run aqi.py"""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

REQUIRED_COLUMNS = ['City', 'Date', 'AQI']
SAMPLE_FILE = Path(__file__).parent / 'aqi.csv'

# US EPA categories: name, upper limit, color.
AQI_CATEGORIES = [
    ('Good', 50, '#00e400'),
    ('Moderate', 100, '#ffff00'),
    ('Unhealthy for sensitive groups', 150, '#ff7e00'),
    ('Unhealthy', 200, '#ff0000'),
    ('Very unhealthy', 300, '#8f3f97'),
    ('Hazardous', 500, '#7e0023'),
]


def load_data(source):
    """Read a CSV file or upload. Raises ValueError with a readable message if it is not usable."""
    try:
        data = pd.read_csv(source)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as error:
        raise ValueError('This file is not a valid CSV.') from error

    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}.")

    data = data[REQUIRED_COLUMNS].copy()
    data['Date'] = pd.to_datetime(data['Date'], errors='coerce')
    data['AQI'] = pd.to_numeric(data['AQI'], errors='coerce')

    invalid = data.isna().any(axis=1)
    if invalid.any():
        # The header is row 1, so the first data row is row 2.
        raise ValueError(f'Row {data.index[invalid][0] + 2} has an empty or invalid value.')
    if data.empty:
        raise ValueError('This file has no data.')

    return data.sort_values(['City', 'Date'], ignore_index=True)


def category(aqi):
    """Return the EPA category name for an AQI value."""
    for name, upper, _ in AQI_CATEGORIES:
        if aqi <= upper:
            return name
    return AQI_CATEGORIES[-1][0]


def summarize(data):
    """Return the average and the worst reading of each city, worst city first."""
    worst = data.loc[data.groupby('City')['AQI'].idxmax()].set_index('City')
    summary = pd.DataFrame({
        'Average AQI': data.groupby('City')['AQI'].mean().round(1),
        'Worst AQI': worst['AQI'],
        'Worst date': worst['Date'].dt.strftime('%Y-%m-%d'),
        'Category on worst date': worst['AQI'].map(category),
    })
    return summary.sort_values('Average AQI', ascending=False).reset_index()


def build_figure(data):
    """Plot one line per city over the EPA category bands."""
    figure = go.Figure()
    top = data['AQI'].max() * 1.1

    lower = 0
    for name, upper, color in AQI_CATEGORIES:
        if lower < top:
            figure.add_hrect(
                y0=lower, y1=min(upper, top), fillcolor=color, opacity=0.12, line_width=0, layer='below',
                annotation_text=name, annotation_position='top left',
            )
        lower = upper

    for city, readings in data.groupby('City'):
        figure.add_scatter(x=readings['Date'], y=readings['AQI'], name=city, mode='lines+markers')

    figure.update_layout(xaxis_title='Date', yaxis_title='AQI', yaxis_range=[0, top], margin_t=20)
    return figure


def main():
    st.set_page_config(page_title='Air Quality Index', layout='wide')
    st.title('Air Quality Index')

    upload = st.file_uploader('Upload a CSV file with the columns City, Date and AQI', type='csv')
    if upload is None:
        st.caption('Showing the sample data. Upload a file to see your own.')

    try:
        data = load_data(upload or SAMPLE_FILE)
    except ValueError as error:
        st.error(str(error))
        return

    all_cities = data['City'].unique().tolist()
    cities = st.multiselect('Cities', all_cities, default=all_cities)
    if not cities:
        st.info('Select at least one city.')
        return

    selected = data[data['City'].isin(cities)]
    st.plotly_chart(build_figure(selected))
    st.dataframe(summarize(selected), hide_index=True)


if __name__ == '__main__':
    main()
