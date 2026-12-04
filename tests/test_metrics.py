import numpy as np
import pandas as pd
import pytest

from utils import metrics, ui
from utils.filters import Selection, apply


def test_wilson_interval_known_value():
    low, high = metrics.wilson_interval(50, 100)
    assert low == pytest.approx(0.4038, abs=1e-4)
    assert high == pytest.approx(0.5962, abs=1e-4)


def test_wilson_interval_handles_empty_and_extremes():
    low, high = metrics.wilson_interval(0, 0)
    assert np.isnan(low) and np.isnan(high)
    low, high = metrics.wilson_interval(0, 20)
    assert low == 0 and 0 < high < 0.2


def test_rate_difference_is_antisymmetric():
    diff, low, high = metrics.rate_difference(80, 100, 60, 100)
    back, back_low, back_high = metrics.rate_difference(60, 100, 80, 100)
    assert diff == pytest.approx(0.2) and low < diff < high
    assert back == pytest.approx(-diff)
    assert back_low == pytest.approx(-high) and back_high == pytest.approx(-low)


def test_headline_numbers_match_the_raw_file(raw, reviews):
    """Recompute the headline figures straight from the CSV, without the dashboard code."""
    stats = metrics.headline_stats(reviews)
    assert stats["reviews"] == len(raw) == 23486
    assert stats["rating"] == pytest.approx(raw["Rating"].mean())
    assert stats["recommend"] == pytest.approx(raw["Recommended IND"].mean())
    assert stats["low"] == pytest.approx((raw["Rating"] <= 2).mean())
    assert stats["products"] == raw["Clothing ID"].nunique()
    body = raw["Review Text"].fillna("").str.strip() != ""
    title = raw["Title"].fillna("").str.strip() != ""
    assert int(reviews["has_text"].sum()) == int((body | title).sum()) == 22642
    assert int((~body).sum()) == 845


def test_prepare_cleans_the_source(reviews):
    assert "Initmates" not in set(reviews["division"])
    assert "Intimates" in set(reviews["division"])
    assert reviews["age_band"].notna().all()
    assert not reviews["department"].isna().any()


def test_group_table_flags_only_real_excess():
    rows = ([{"g": "bad", "rating": 1}] * 40 + [{"g": "bad", "rating": 5}] * 60 +
            [{"g": "ok", "rating": 1}] * 5 + [{"g": "ok", "rating": 5}] * 95)
    df = pd.DataFrame(rows).assign(recommended=1, has_text=False, has_problem=False,
                                   low=lambda d: d["rating"] <= 2)
    for key in ("runs_small", "runs_large", "shape", "too_long", "too_short", "thin", "itchy", "cheap",
                "durability", "not_as_pictured"):
        df[f"sig_{key}"] = False
    table = metrics.group_table(df, "g").set_index("g")
    assert table.loc["bad", "status"] == metrics.CLEARLY_ABOVE
    assert table.loc["ok", "status"] == metrics.NOT_ABOVE
    assert table.index[0] == "bad"  # strongest evidence first


def test_sizing_verdict_needs_enough_mentions(reviews):
    assert metrics.sizing_verdict(reviews.head(0)).startswith("Too few")
    assert "runs large" in metrics.sizing_verdict(reviews).lower() or "Leans large" in metrics.sizing_verdict(reviews)


def test_selection_filters_combine_and_empty_means_all(reviews):
    assert len(apply(reviews, Selection())) == len(reviews)
    dresses = apply(reviews, Selection(departments=("Dresses",)))
    assert set(dresses["department"]) == {"Dresses"}
    both = apply(reviews, Selection(departments=("Dresses",), ages=("65+",)))
    assert set(both["age_band"]) == {"65+"} and len(both) < len(dresses)
    assert Selection(departments=("Tops",)).describe() == ["Department: Tops"]
    assert not Selection().active


def test_csv_export_defuses_spreadsheet_formulas():
    out = ui.to_csv(pd.DataFrame({"text": ["=HYPERLINK(\"x\")", "+1", "-1", "@a", "fine"], "n": [1, 2, 3, 4, 5]}))
    lines = out.decode("utf-8-sig").splitlines()[1:]
    assert all(line.startswith(("'", "fine")) or line.startswith('"\'') for line in lines)
    assert not any(line.startswith(("=", "+", "-", "@")) for line in lines)


def test_highlight_escapes_html():
    import re
    out = ui.highlight("<b>small</b> fit", [re.compile("small")])
    assert "<b>" not in out and "<mark>small</mark>" in out
