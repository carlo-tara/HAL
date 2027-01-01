"""Test per csv_stats. ROSSI by design (pilota T08)."""

from csv_stats import mean, pmax, pmin


def test_mean():
    assert mean([1, 2, 3]) == 2.0
    assert mean([]) is None


def test_pmin_pmax():
    assert pmin([4, 2, 9]) == 2
    assert pmax([4, 2, 9]) == 9
    assert pmin([]) is None
    assert pmax([]) is None
