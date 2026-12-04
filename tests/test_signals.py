import pytest

from utils.signals import find_signals, normalise, says_true_to_size


def found(text: str) -> set:
    return find_signals(normalise(text))


@pytest.mark.parametrize("text, expected", [
    ("It runs small and the fabric is see-through.", {"runs_small", "thin"}),
    ("Runs large, way too loose on me", {"runs_large"}),
    ("Not as pictured, looks cheap", {"not_as_pictured", "cheap"}),
    ("The colour is different from the photo", {"not_as_pictured"}),
    ("Lovely dress, fits perfectly", set()),
    ("", set()),
])
def test_complaints_are_found(text, expected):
    assert found(text) == expected


@pytest.mark.parametrize("text", [
    "This is not too long, perfect fit",
    "Not see-through at all, great fabric",
    "doesn't run small, fits well",
])
def test_negated_complaints_are_ignored(text):
    assert found(text) == set()


def test_curly_apostrophes_are_normalised():
    assert found("it doesn’t run small") == set()


def test_true_to_size_respects_negation():
    assert says_true_to_size(normalise("True to size and soft"))
    assert says_true_to_size(normalise("true-to-size"))
    assert not says_true_to_size(normalise("not true to size"))
