"""Deterministic calendar edge cases independent of Home Assistant."""

from datetime import date

import pytest

from custom_components.temporal_conditions import temporal as t

D = date.fromisoformat


@pytest.mark.parametrize(
    ("today", "start", "end", "annual", "expected"),
    [
        ("2026-06-01", "2026-06-01", "2026-06-30", False, True),
        ("2026-06-30", "2026-06-01", "2026-06-30", False, True),
        ("2026-07-01", "2026-06-01", "2026-06-30", False, False),
        ("2027-01-02", "2026-12-15", "2027-01-07", True, True),
        ("2027-02-01", "2026-12-15", "2027-01-07", True, False),
        ("2026-12-20", "2026-12-15", "2027-01-07", True, True),
        ("2028-02-29", "2024-02-29", "2024-02-29", True, True),
        ("2027-02-28", "2024-02-29", "2024-02-29", True, False),
        ("2027-03-01", "2024-02-29", "2024-02-29", True, False),
        ("2026-06-01", "2026-06-01", "2026-06-01", False, True),
        ("2026-06-02", "2026-06-01", "2026-06-01", False, False),
    ],
)
def test_between(today, start, end, annual, expected):
    assert t.is_between_dates(D(today), D(start), D(end), annual) is expected


def test_invalid_interval():
    with pytest.raises(ValueError):
        t.is_between_dates(D("2026-01-01"), D("2026-02-01"), D("2026-01-01"))


@pytest.mark.parametrize("predicate", [t.is_before_date, t.is_after_date])
@pytest.mark.parametrize("annual", [True, False])
@pytest.mark.parametrize("inclusive", [True, False])
def test_equal_bounds(predicate, annual, inclusive):
    assert predicate(D("2024-02-29"), D("2024-02-29"), annual, inclusive) is inclusive


@pytest.mark.parametrize(
    ("today", "bound", "annual", "before", "after"),
    [
        ("2027-02-28", "2024-02-29", True, True, False),
        ("2027-03-01", "2024-02-29", True, False, True),
        ("2025-12-31", "2026-01-01", False, True, False),
        ("2025-12-31", "2026-01-01", True, False, True),
    ],
)
def test_bounds(today, bound, annual, before, after):
    assert t.is_before_date(D(today), D(bound), annual) is before
    assert t.is_after_date(D(today), D(bound), annual) is after


@pytest.mark.parametrize("month", range(1, 13))
def test_months_and_seasons(month):
    today = date(2026, month, 1)
    assert t.is_month(today, [month])
    assert not t.is_month(today, [month % 12 + 1])
    expected = (
        "winter"
        if month in (12, 1, 2)
        else "spring"
        if month in (3, 4, 5)
        else "summer"
        if month in (6, 7, 8)
        else "autumn"
    )
    assert t.is_season(today, [expected], "north")
    assert t.is_season(today, [expected], "auto", 0)
    assert t.is_season(today, [expected], "auto", 48)
    assert not t.is_season(today, [expected], "south")
    assert not t.is_season(today, [expected], "auto", -33)


@pytest.mark.parametrize(
    ("seasons", "hemisphere"), [([], "north"), (["bad"], "north"), (["summer"], "bad")]
)
def test_invalid_seasons(seasons, hemisphere):
    with pytest.raises(ValueError):
        t.is_season(D("2026-07-01"), seasons, hemisphere)


@pytest.mark.parametrize(
    ("today", "weeks", "expected"),
    [
        ("2021-01-01", [53], True),
        ("2021-01-04", [53], False),
        ("2024-12-30", [1], True),
        ("2026-07-01", [1], False),
    ],
)
def test_iso_week(today, weeks, expected):
    assert t.is_week(D(today), weeks) is expected


@pytest.mark.parametrize(
    ("today", "days", "last", "expected"),
    [
        ("2026-04-30", [31], False, False),
        ("2026-02-28", [], True, True),
        ("2024-02-29", [], True, True),
        ("2024-02-28", [], True, False),
        ("2026-01-31", [], True, True),
        ("2026-04-30", [], True, True),
        ("2026-04-15", [1, 15], False, True),
        ("2026-04-01", [1], True, True),
    ],
)
def test_month_days(today, days, last, expected):
    assert t.is_day_of_month(D(today), days, last) is expected


def test_no_days():
    with pytest.raises(ValueError):
        t.is_day_of_month(D("2026-01-01"))


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        ("2026-12-31", False),
        ("2027-01-01", True),
        ("2027-01-07", True),
        ("2027-01-08", False),
        ("2027-01-14", False),
        ("2027-01-15", True),
    ],
)
def test_recurring(today, expected):
    assert t.is_recurring_period(D(today), D("2027-01-01"), 14, 7) is expected


@pytest.mark.parametrize(("cycle", "active"), [(0, 1), (-1, 1), (7, 0), (7, 8)])
def test_invalid_cycle(cycle, active):
    with pytest.raises(ValueError):
        t.is_recurring_period(D("2027-01-01"), D("2027-01-01"), cycle, active)


def test_full_cycle_and_leap_day():
    assert t.is_recurring_period(D("2024-03-01"), D("2024-02-28"), 3, 3)
    assert not t.is_recurring_period(D("2024-03-01"), D("2024-02-28"), 3, 2)
