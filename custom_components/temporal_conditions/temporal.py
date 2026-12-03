"""Pure calendar-date predicates, independent of Home Assistant."""

from calendar import monthrange
from collections.abc import Collection
from datetime import date

from .const import HEMISPHERES, SEASONS


def _month_day(value: date) -> tuple[int, int]:
    """Return the annual comparison key without replacing leap days."""
    return value.month, value.day


def is_between_dates(
    today: date, start_date: date, end_date: date, annual: bool = False
) -> bool:
    """Check inclusive bounds, allowing annual intervals to cross New Year."""
    if not annual:
        if end_date < start_date:
            raise ValueError("end_date must not precede start_date")
        return start_date <= today <= end_date
    current, start, end = map(_month_day, (today, start_date, end_date))
    if start <= end:
        return start <= current <= end
    return current >= start or current <= end


def is_before_date(
    today: date, date: date, annual: bool = False, inclusive: bool = False
) -> bool:
    """Check a calendar or annual upper bound."""
    current, bound = (_month_day(today), _month_day(date)) if annual else (today, date)
    return current <= bound if inclusive else current < bound


def is_after_date(
    today: date, date: date, annual: bool = False, inclusive: bool = False
) -> bool:
    """Check a calendar or annual lower bound."""
    current, bound = (_month_day(today), _month_day(date)) if annual else (today, date)
    return current >= bound if inclusive else current > bound


def is_month(today: date, months: Collection[int]) -> bool:
    """Check selected months."""
    return today.month in months


def is_season(
    today: date,
    seasons: Collection[str],
    hemisphere: str = "auto",
    latitude: float = 0,
) -> bool:
    """Check meteorological seasons; zero latitude conventionally means north."""
    if hemisphere not in HEMISPHERES or not seasons or not set(seasons) <= set(SEASONS):
        raise ValueError("Invalid season or hemisphere")
    south = hemisphere == "south" or (hemisphere == "auto" and latitude < 0)
    index = ((today.month % 12) // 3 - 1 + (2 if south else 0)) % 4
    return SEASONS[index] in seasons


def is_week(today: date, weeks: Collection[int]) -> bool:
    """Check ISO week numbers, including weeks belonging to adjacent ISO years."""
    return today.isocalendar().week in weeks


def is_day_of_month(
    today: date, days: Collection[int] = (), include_last_day: bool = False
) -> bool:
    """Check explicit days or the actual final day of the month."""
    if not days and not include_last_day:
        raise ValueError("Select a day or enable include_last_day")
    return today.day in days or (
        include_last_day and today.day == monthrange(today.year, today.month)[1]
    )


def is_recurring_period(
    today: date, anchor_date: date, cycle_days: int, active_days: int
) -> bool:
    """Check the active start of each calendar-day cycle, never before its anchor."""
    if not 0 < active_days <= cycle_days:
        raise ValueError("Require 0 < active_days <= cycle_days")
    elapsed_days = (today - anchor_date).days
    return elapsed_days >= 0 and elapsed_days % cycle_days < active_days
