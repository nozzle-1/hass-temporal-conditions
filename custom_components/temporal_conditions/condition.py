"""Adapt pure date predicates to Home Assistant's integration-condition API."""

from collections.abc import Callable
from typing import Any, ClassVar, Unpack, cast

import voluptuous as vol
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.condition import (
    Condition,
    ConditionChecker,
    ConditionCheckParams,
    ConditionConfig,
)
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from . import temporal
from .const import HEMISPHERES, SEASONS


def _integer(value: Any) -> int:
    """Accept selector numeric strings and integral numbers, never bool or fractions."""
    if isinstance(value, bool):
        raise vol.Invalid("Expected an integer")
    try:
        result = int(value)
        if float(value) != result:
            raise ValueError
    except (TypeError, ValueError, OverflowError) as err:
        raise vol.Invalid("Expected an integer") from err
    return result


def _selection(maximum: int) -> Callable[[Any], list[int]]:
    """Validate a nonempty integer list, including native select string values."""
    return vol.All(
        [vol.All(_integer, vol.Range(min=1, max=maximum))], vol.Length(min=1)
    )


def _date_order(options: ConfigType) -> ConfigType:
    """Reject reversed absolute date intervals."""
    if not options["annual"] and options["end_date"] < options["start_date"]:
        raise vol.Invalid("end_date must not precede start_date")
    return options


def _day_selection(options: ConfigType) -> ConfigType:
    """Require at least one explicit day or the last-day option."""
    if not options["days"] and not options["include_last_day"]:
        raise vol.Invalid("Select a day or enable include_last_day")
    return options


def _cycle_lengths(options: ConfigType) -> ConfigType:
    """Reject cycles with an active interval longer than the cycle."""
    if options["active_days"] > options["cycle_days"]:
        raise vol.Invalid("active_days must not exceed cycle_days")
    return options


_ANNUAL = {vol.Optional("annual", default=False): cv.boolean}
_DATE_BOUND = {
    vol.Required("date"): cv.date,
    **_ANNUAL,
    vol.Optional("inclusive", default=False): cv.boolean,
}
_POSITIVE_INTEGER = vol.All(_integer, vol.Range(min=1))


class TemporalCondition(Condition):
    """Shared validation and on-demand evaluation for calendar predicates."""

    _options_schema: ClassVar[Any]
    _predicate: ClassVar[Callable[..., bool]]

    @classmethod
    async def async_validate_config(
        cls, hass: HomeAssistant, config: ConfigType
    ) -> ConfigType:
        """Validate all condition-specific fields using Home Assistant validators."""
        return cast(
            ConfigType,
            vol.Schema({vol.Required("options"): cls._options_schema})(config),
        )

    def __init__(self, hass: HomeAssistant, config: ConditionConfig) -> None:
        """Keep the validated options private to this condition instance."""
        super().__init__(hass, config)
        assert config.options is not None
        self._options = dict(config.options)

    def _async_check(self, **kwargs: Unpack[ConditionCheckParams]) -> bool:
        """Evaluate with the current Home Assistant local date, never a cached day."""
        options = dict(self._options)
        if isinstance(self, SeasonCondition):
            options["latitude"] = self._hass.config.latitude
        return self._predicate(dt_util.now().date(), **options)

    async def async_get_checker(self) -> ConditionChecker:
        """Return the callable consumed by the published Home Assistant API."""
        return self._async_check


class BetweenDatesCondition(TemporalCondition):
    """Check an inclusive date interval."""

    _predicate = staticmethod(temporal.is_between_dates)
    _options_schema = vol.All(
        {
            vol.Required("start_date"): cv.date,
            vol.Required("end_date"): cv.date,
            **_ANNUAL,
        },
        _date_order,
    )


class BeforeDateCondition(TemporalCondition):
    """Check an upper date bound."""

    _predicate = staticmethod(temporal.is_before_date)
    _options_schema = _DATE_BOUND


class AfterDateCondition(TemporalCondition):
    """Check a lower date bound."""

    _predicate = staticmethod(temporal.is_after_date)
    _options_schema = _DATE_BOUND


class MonthCondition(TemporalCondition):
    """Check selected months."""

    _predicate = staticmethod(temporal.is_month)
    _options_schema = {vol.Required("months"): _selection(12)}


class SeasonCondition(TemporalCondition):
    """Check meteorological seasons using configured or automatic hemisphere."""

    _predicate = staticmethod(temporal.is_season)
    _options_schema = {
        vol.Required("seasons"): vol.All([vol.In(SEASONS)], vol.Length(min=1)),
        vol.Optional("hemisphere", default="auto"): vol.In(HEMISPHERES),
    }


class WeekCondition(TemporalCondition):
    """Check ISO week numbers."""

    _predicate = staticmethod(temporal.is_week)
    _options_schema = {vol.Required("weeks"): _selection(53)}


class DayOfMonthCondition(TemporalCondition):
    """Check explicit month days and optionally the last actual day."""

    _predicate = staticmethod(temporal.is_day_of_month)
    _options_schema = vol.All(
        {
            vol.Optional("days", default=list): [
                vol.All(_integer, vol.Range(min=1, max=31))
            ],
            vol.Optional("include_last_day", default=False): cv.boolean,
        },
        _day_selection,
    )


class RecurringPeriodCondition(TemporalCondition):
    """Check active days in a repeating calendar cycle."""

    _predicate = staticmethod(temporal.is_recurring_period)
    _options_schema = vol.All(
        {
            vol.Required("anchor_date"): cv.date,
            vol.Required("cycle_days"): _POSITIVE_INTEGER,
            vol.Required("active_days"): _POSITIVE_INTEGER,
        },
        _cycle_lengths,
    )


CONDITIONS: dict[str, type[Condition]] = {
    "between_dates": BetweenDatesCondition,
    "before_date": BeforeDateCondition,
    "after_date": AfterDateCondition,
    "is_month": MonthCondition,
    "is_season": SeasonCondition,
    "is_week": WeekCondition,
    "is_day_of_month": DayOfMonthCondition,
    "recurring_period": RecurringPeriodCondition,
}


async def async_get_conditions(hass: HomeAssistant) -> dict[str, type[Condition]]:
    """Expose the eight conditions through Home Assistant platform discovery."""
    return CONDITIONS
