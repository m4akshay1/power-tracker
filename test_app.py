"""Run with: pytest"""
import pytest
from streamlit.testing.v1 import AppTest

from common import miles


def page(name):
    app = AppTest.from_file(f"pages/{name}.py", default_timeout=60).run()
    assert not app.exception
    return app


def values(app):
    assert not app.exception
    return [m.value for m in app.metric]


def delays(wait=0, states=()):
    app = page("delays")
    app.multiselect[0].set_value(list(states))
    app.slider[0].set_value(wait)
    return values(app.run())[:2]


def test_delays():
    assert delays(0) == ["26%", "51 of 197"]
    assert delays(12) == ["82%", "162 of 197"]
    assert delays(0, ["AZ"]) == ["52%", "12 of 23"]


def test_planned_total():
    assert values(page("planned"))[0] == "294,979 MW"


def test_distance():
    # Salt Lake City to Denver is about 370 miles in a straight line
    assert miles(40.7608, -111.8910, 39.7392, -104.9903) == pytest.approx(371, abs=3)


def test_bigger_circle_finds_more():
    app = page("nearby")
    small = values(app)
    app.slider[0].set_value(100)
    big = values(app.run())
    number = lambda text: float(text.replace(",", "").split()[0])
    assert all(number(b) >= number(s) for s, b in zip(small, big))


def test_every_page_opens():
    page("growth")
    assert not AppTest.from_file("app.py", default_timeout=60).run().exception
