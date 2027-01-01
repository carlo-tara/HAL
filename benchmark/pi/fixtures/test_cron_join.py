"""Test per cron_join.matches_dow. ROSSI by design (pilota T05).

2027-01-03 = domenica, 2027-01-04 = lunedì. Cron: 0=dom, 1=lun.
"""

from datetime import date

from cron_join import matches_dow


def test_domenica():
    assert matches_dow("0", date(2027, 1, 3))


def test_lunedi():
    assert matches_dow("1", date(2027, 1, 4))


def test_negativo():
    assert not matches_dow("0", date(2027, 1, 4))
