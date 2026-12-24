from io import BytesIO

import pytest
from streamlit.testing.v1 import AppTest

from aqi import SAMPLE_FILE, build_figure, category, load_data, summarize


def csv(text):
    return BytesIO(text.encode())


def test_reads_the_given_file_and_sorts_by_date():
    data = load_data(csv('City,Date,AQI\nRio,2022-02-01,40\nRio,2022-01-01,30\n'))
    assert data['AQI'].tolist() == [30, 40]


@pytest.mark.parametrize(('text', 'message'), [
    ('', 'not a valid CSV'),
    ('City,Date\nRio,2022-01-01\n', 'Missing columns: AQI'),
    ('City,Date,AQI\n', 'no data'),
    ('City,Date,AQI\nRio,2022-01-01,40\nRio,2022-02-01,high\n', 'Row 3'),
    ('City,Date,AQI\nRio,someday,40\n', 'Row 2'),
])
def test_unusable_files_are_explained(text, message):
    with pytest.raises(ValueError, match=message):
        load_data(csv(text))


@pytest.mark.parametrize(('aqi', 'expected'), [
    (0, 'Good'), (50, 'Good'), (51, 'Moderate'), (150, 'Unhealthy for sensitive groups'), (900, 'Hazardous'),
])
def test_category_limits(aqi, expected):
    assert category(aqi) == expected


def test_summary_of_the_sample_data():
    worst_city = summarize(load_data(SAMPLE_FILE)).iloc[0]
    assert worst_city['City'] == 'Los Angeles'
    assert worst_city['Worst AQI'] == 108
    assert worst_city['Worst date'] == '2022-08-01'


def test_figure_has_a_line_per_city():
    figure = build_figure(load_data(SAMPLE_FILE))
    assert [trace.name for trace in figure.data] == ['Chicago', 'Los Angeles', 'New York']


def test_app_renders_and_filters():
    app = AppTest.from_file('aqi.py').run(timeout=30)
    assert not app.exception
    app.multiselect[0].set_value(['Chicago']).run()
    assert app.dataframe[0].value['City'].tolist() == ['Chicago']
    app.multiselect[0].set_value([]).run()
    assert app.info[0].value == 'Select at least one city.'
