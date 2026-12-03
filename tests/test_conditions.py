"""Exercise real Home Assistant validation, composition, scripts, and metadata."""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
import voluptuous as vol
import yaml
from homeassistant.helpers import condition, selector
from homeassistant.helpers.script import Script, async_validate_actions_config
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.temporal_conditions.condition import CONDITIONS
from custom_components.temporal_conditions.const import DOMAIN

ROOT = Path(__file__).parents[1] / "custom_components" / DOMAIN
VALID = {
    "between_dates": {"start_date": "2026-07-01", "end_date": "2026-07-31"},
    "before_date": {"date": "2026-08-01"},
    "after_date": {"date": "2026-06-30"},
    "is_month": {"months": [7]},
    "is_season": {"seasons": ["summer"]},
    "is_week": {"weeks": [27]},
    "is_day_of_month": {"days": [1]},
    "recurring_period": {
        "anchor_date": "2026-07-01",
        "cycle_days": 14,
        "active_days": 7,
    },
}


def config(key, options):
    return {"condition": f"{DOMAIN}.{key}", "options": options}


@pytest.fixture
async def loaded(hass):
    entry = MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.mark.parametrize("key", VALID)
async def test_registered_conditions(hass, loaded, freezer, key):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    validated = await condition.async_validate_condition_config(
        hass, config(key, VALID[key])
    )
    checker = await condition.async_from_config(hass, validated)
    assert checker(hass) is True
    assert f"{DOMAIN}.{key}" in hass.data[condition.CONDITIONS]


INVALID = [
    ("between_dates", {"start_date": "2026-02-01", "end_date": "2026-01-01"}),
    ("between_dates", {"start_date": "2026-02-30", "end_date": "2026-03-01"}),
    ("before_date", {"date": "2025-02-29"}),
    ("after_date", {"date": "no date"}),
    ("is_month", {"months": []}),
    ("is_month", {"months": [0]}),
    ("is_month", {"months": [13]}),
    ("is_month", {"months": [True]}),
    ("is_month", {"months": [1.5]}),
    ("is_month", {"months": [None]}),
    ("is_month", {"months": "1"}),
    ("is_week", {"weeks": [54]}),
    ("is_week", {"weeks": [0]}),
    ("is_week", {"weeks": []}),
    ("is_season", {"seasons": []}),
    ("is_season", {"seasons": ["monsoon"]}),
    ("is_season", {"seasons": ["summer"], "hemisphere": "east"}),
    ("is_day_of_month", {}),
    ("is_day_of_month", {"days": []}),
    ("is_day_of_month", {"days": [32]}),
    ("is_day_of_month", {"days": [0]}),
    (
        "recurring_period",
        {"anchor_date": "2026-01-01", "cycle_days": 0, "active_days": 1},
    ),
    (
        "recurring_period",
        {"anchor_date": "2026-01-01", "cycle_days": 7, "active_days": 8},
    ),
    (
        "recurring_period",
        {"anchor_date": "2026-01-01", "cycle_days": 7, "active_days": -1},
    ),
    (
        "recurring_period",
        {"anchor_date": "2026-01-01", "cycle_days": 7.5, "active_days": 1},
    ),
    ("before_date", {"date": "2026-01-01", "annual": "maybe"}),
    ("after_date", {"date": "2026-01-01", "unexpected": True}),
]


@pytest.mark.parametrize(("key", "options"), INVALID)
async def test_invalid_options(hass, loaded, key, options):
    with pytest.raises(vol.Invalid):
        await condition.async_validate_condition_config(hass, config(key, options))


@pytest.mark.parametrize("key", VALID)
async def test_missing_options(hass, loaded, key):
    with pytest.raises(vol.Invalid):
        await condition.async_validate_condition_config(
            hass, {"condition": f"{DOMAIN}.{key}"}
        )


@pytest.mark.parametrize("key", VALID)
async def test_missing_required_fields(hass, loaded, key):
    for field in VALID[key]:
        options = dict(VALID[key])
        del options[field]
        with pytest.raises(vol.Invalid):
            await condition.async_validate_condition_config(hass, config(key, options))


async def test_native_select_strings_and_number_values(hass, loaded, freezer):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    for key, options in [
        ("is_month", {"months": ["7"]}),
        ("is_week", {"weeks": ["27"]}),
        ("is_day_of_month", {"days": ["1"]}),
        ("is_day_of_month", {"include_last_day": True}),
        (
            "recurring_period",
            {"anchor_date": "2026-07-01", "cycle_days": 14.0, "active_days": 7.0},
        ),
        (
            "between_dates",
            {"start_date": "2026-12-01", "end_date": "2026-07-01", "annual": True},
        ),
    ]:
        validated = await condition.async_validate_condition_config(
            hass, config(key, options)
        )
        checker = await condition.async_from_config(hass, validated)
        assert checker(hass) is (key != "is_day_of_month" or "days" in options)


@pytest.mark.parametrize(
    ("operator", "expected"), [("and", False), ("or", True), ("not", False)]
)
async def test_native_composition(hass, loaded, freezer, operator, expected):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    cfg = {
        "condition": operator,
        "conditions": [
            config("is_month", {"months": [7]}),
            config("is_month", {"months": [8]}),
        ],
    }
    validated = await condition.async_validate_condition_config(hass, cfg)
    checker = await condition.async_from_config(hass, validated)
    assert checker(hass) is expected


async def test_instances_are_independent_and_recheck_date(hass, loaded, freezer):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    checkers = []
    for months in [[7], [8]]:
        cfg = await condition.async_validate_condition_config(
            hass, config("is_month", {"months": months})
        )
        checkers.append(await condition.async_from_config(hass, cfg))
    assert [checker(hass) for checker in checkers] == [True, False]
    freezer.move_to("2026-08-01 10:00:00+00:00")
    assert [checker(hass) for checker in checkers] == [False, True]


@pytest.mark.parametrize(
    ("utc", "local_date"),
    [
        ("2026-07-01T22:30:00+00:00", "2026-07-02"),
        ("2026-03-29T00:30:00+00:00", "2026-03-29"),
        ("2026-03-29T01:30:00+00:00", "2026-03-29"),
        ("2026-10-25T00:30:00+00:00", "2026-10-25"),
        ("2026-10-25T01:30:00+00:00", "2026-10-25"),
    ],
)
async def test_local_date_and_dst(hass, loaded, freezer, utc, local_date):
    await hass.config.async_set_time_zone("Europe/Paris")
    freezer.move_to(utc)
    cfg = await condition.async_validate_condition_config(
        hass,
        config("between_dates", {"start_date": local_date, "end_date": local_date}),
    )
    checker = await condition.async_from_config(hass, cfg)
    assert (
        dt_util.now().date()
        == datetime.fromisoformat(utc).astimezone(ZoneInfo("Europe/Paris")).date()
    )
    assert checker(hass) is True


@pytest.mark.parametrize(
    ("latitude", "expected"), [(48, True), (0, True), (-33, False)]
)
async def test_auto_hemisphere(hass, loaded, freezer, latitude, expected):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    hass.config.latitude = latitude
    cfg = await condition.async_validate_condition_config(
        hass, config("is_season", {"seasons": ["summer"]})
    )
    checker = await condition.async_from_config(hass, cfg)
    assert checker(hass) is expected


async def test_script_execution(hass, loaded, freezer):
    freezer.move_to("2026-07-01 10:00:00+00:00")
    events = []
    hass.bus.async_listen("temporal_test", events.append)
    for months in [[7], [8]]:
        sequence = [config("is_month", {"months": months}), {"event": "temporal_test"}]
        sequence = await async_validate_actions_config(hass, sequence)
        script = Script(hass, sequence, "Temporal test", DOMAIN)
        await script.async_run()
    await hass.async_block_till_done()
    assert len(events) == 1


async def test_metadata_and_translations(hass, loaded):
    metadata = yaml.safe_load((ROOT / "conditions.yaml").read_text())
    icons = json.loads((ROOT / "icons.json").read_text())["conditions"]
    assert metadata.keys() == CONDITIONS.keys() == icons.keys() == VALID.keys()
    translations = [
        json.loads((ROOT / "translations" / f"{lang}.json").read_text())
        for lang in ("en", "fr")
    ]
    assert json.loads((ROOT / "strings.json").read_text()) == translations[0]
    descriptions = await condition.async_get_all_descriptions(hass)
    for key, data in metadata.items():
        normalized = {
            field: {**info, "selector": selector.validate_selector(info["selector"])}
            for field, info in data["fields"].items()
        }
        assert descriptions[f"{DOMAIN}.{key}"]["fields"] == normalized
        for translation in translations:
            text = translation["conditions"][key]
            assert text["name"] and text["description"]
            assert text["fields"].keys() == data["fields"].keys()
            for field, info in data["fields"].items():
                assert (
                    text["fields"][field]["name"]
                    and text["fields"][field]["description"]
                )
                native = selector.selector(info["selector"])
                if "default" in info:
                    native(info["default"])
                if "translation_key" in info["selector"].get("select", {}):
                    select = info["selector"]["select"]
                    assert (
                        set(select["options"])
                        == translation["selector"][select["translation_key"]][
                            "options"
                        ].keys()
                    )
        for field in VALID[key]:
            native = selector.selector(data["fields"][field]["selector"])
            value = VALID[key][field]
            if isinstance(value, list) and value and isinstance(value[0], int):
                value = list(map(str, value))
            native(value)


async def test_real_automation_run(hass, loaded, freezer):
    """Run automation triggers and actions with two independent month conditions."""
    from homeassistant.setup import async_setup_component

    freezer.move_to("2026-07-01 10:00:00+00:00")
    events = []
    hass.bus.async_listen("temporal_action_ran", events.append)
    automations = [
        {
            "alias": f"Temporal month {month}",
            "triggers": [{"trigger": "event", "event_type": "temporal_trigger"}],
            "conditions": [config("is_month", {"months": [month]})],
            "actions": [
                {"event": "temporal_action_ran", "event_data": {"month": month}}
            ],
        }
        for month in [7, 8]
    ]
    assert await async_setup_component(hass, "automation", {"automation": automations})
    await hass.async_block_till_done()
    hass.bus.async_fire("temporal_trigger")
    await hass.async_block_till_done()
    assert [event.data["month"] for event in events] == [7]
    freezer.move_to("2026-08-01 10:00:00+00:00")
    hass.bus.async_fire("temporal_trigger")
    await hass.async_block_till_done()
    assert [event.data["month"] for event in events] == [7, 8]
