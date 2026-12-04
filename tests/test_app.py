"""Open every page the way a visitor would and check nothing raises."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["overview", "products", "complaints", "compare", "customers", "reviews", "analyzer", "method"]


@pytest.fixture(scope="module")
def app():
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(app, page):
    app.switch_page(f"views/{page}.py").run()
    assert not app.exception, [e.message for e in app.exception]


def test_overview_shows_the_headline_numbers(app):
    app.switch_page("views/overview.py").run()
    values = [m.value for m in app.metric]
    assert "23,486" in values and "4.20" in values and "82.2%" in values
