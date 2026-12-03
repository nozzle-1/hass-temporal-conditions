# Temporal Conditions

<img src="custom_components/temporal_conditions/brand/icon.png" alt="Temporal Conditions calendar and clock icon" width="64" height="64">

Additional temporal conditions for Home Assistant automations and scripts, with
native graphical configuration. No entities, helpers, calendars, network access,
runtime dependencies, polling, or scheduled tasks are needed.

## Compatibility

The supported minimum is **Home Assistant Core 2026.3.2**, tested with Python 3.14
and `pytest-homeassistant-custom-component==0.13.318`. This is the verified support
floor, not a claim that the API first appeared in that release. Earlier releases
are not supported. Later releases require the same integration-condition API;
compatibility with an untested release is not guaranteed. See
[API research and validation](docs/validation.md).

The integration uses the official `Condition`, `ConditionConfig`,
`async_validate_config`, `async_get_checker`, and `async_get_conditions` APIs.
It supplies `conditions.yaml`, translations, and icons through native discovery.
No frontend or Core changes are made.

## Conditions

| Condition | Options | Example use |
| --- | --- | --- |
| Between dates | Start, end, annual | Christmas decorations |
| Before date | Date, annual, inclusive | Stop seasonal watering |
| After date | Date, annual, inclusive | Begin a seasonal schedule |
| Month of the year | One or more months | Summer-only automation |
| Season | One or more seasons, hemisphere | Meteorological summer |
| Week of the year | One or more ISO weeks | Selected work weeks |
| Day of the month | Days and/or last day | Monthly accounting |
| Recurring period | Anchor, cycle, active days | Alternating custody weeks |

## What can I automate?

Start with something you already want your home to do, then add a date condition
in the automation editor to decide when it should happen. Each example below can
be configured in the graphical interface. The trigger starts the automation;
the temporal condition lets it continue only on matching days.

### Turn on Christmas decorations every year

**“I want my decorations to turn on at sunset, but only during the holidays.”**

Use your usual sunset trigger and an action that turns on your decorations.
Add **Between dates**, choose December 1 as the start and January 7 as the end,
and enable **Repeat annually**. Both dates are included, and the period carries
on through New Year without needing to edit the automation each December.

### Pause a morning routine while you are away

**“I don't want the usual morning announcements during my trip.”**

Keep the morning routine's existing trigger and actions. Add a native **NOT**
block containing **Between dates**, set to your departure and return dates,
and leave **Repeat annually** off. The routine skips those dates, including
both travel days, and resumes the following day.

### Stop a temporary reminder on a chosen date

**“Remind me to check the seedlings each morning until June 1.”**

Use a daily morning trigger and your preferred notification action. Add
**Before date**, select June 1, and leave **Repeat annually** and
**Include selected date** off. The last reminder is on May 31. Enable
**Include selected date** if you also want a reminder on June 1.

### Start a routine from a specific date

**“My new work schedule starts on September 1. Until then, keep my mornings as they are.”**

Create the new morning routine with its usual time trigger and actions. Add
**After date**, choose September 1, enable **Include selected date**, and leave
**Repeat annually** off. The routine can run from September 1 onward, including
in later years.

### Run the pool routine only during selected months

**“I only need my scheduled pool routine in June, July, and August.”**

Add **Month of the year** to your scheduled pool automation and select
**June**, **July**, and **August**. Your existing actions run only in those
months, every year. Change the selected months whenever your pool season changes.

### Use warmer lighting on winter evenings

**“When my evening lights turn on, I want a cosy scene during winter.”**

Use your evening trigger, add **Season**, select **Winter**, and keep
**Hemisphere** on **Automatic**. Choose your cosy lighting scene as the action.
Winter follows the meteorological seasons for your Home Assistant location:
December–February in the north and June–August in the south.

### Adjust a routine for known weeks of the year

**“During my summer break, I want an evening reminder to check the garden.”**

Use a daily evening trigger with a notification action. Add **Week of the year**
and select the ISO week numbers that cover your break, for example **28**, **29**,
and **30**. The selection repeats each year; update it if your break moves.
For a trip with exact start and end dates, use **Between dates** instead.

### Get a reminder on the actual last day of every month

**“Remind me to record my meter readings before the month ends.”**

Use an evening time trigger and a notification action. Add **Day of the month**,
leave the day selection empty, and enable **Include last day**. The reminder runs
on the 28th, 29th, 30th, or 31st as appropriate. You can also select **1** and **15**
if you want those extra reminders as well.

### Prepare the house during alternating custody weeks

**“The children stay with me one week out of two. I want their morning routine only on those weeks.”**

Use the morning routine's usual trigger and actions. Add **Recurring period**,
choose the first day of a week when the children are with you as the
**Anchor date**, set **Cycle length** to **14**, and **Active duration** to **7**.
The routine is allowed for seven days, skipped for seven days, then allowed
again. Dates before the anchor are excluded. If the arrangement changes,
update the anchor or cycle settings.

You can combine these conditions with Home Assistant's usual conditions. For
example, an alternating-week morning routine can also require a weekday and
someone to be home. Each automation keeps its own date settings.

## Installation

### Manual

1. Copy `custom_components/temporal_conditions` into your Home Assistant
   configuration directory's `custom_components` folder.
2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration**.
4. Search for **Temporal Conditions** and confirm. Only one instance is allowed;
   no global configuration is requested.

### HACS custom repository

1. Open HACS, choose **Custom repositories**, and add
   `https://github.com/nozzle-1/hass-temporal-conditions` with category **Integration**.
2. Download **Temporal Conditions**, restart, then add the integration as above.

This repository is prepared for custom-repository installation. It is not claimed
to be listed in HACS's default catalog. Public catalog submission and the Home
Assistant Brands submission are separate publishing steps.

## Integration icon

The integration includes its own calendar-and-clock icon, with light and dark
variants and high-resolution images. Home Assistant 2026.3 and newer load these
images directly from the integration's `brand` folder; no catalog registration is
needed. After updating the integration, restart Home Assistant and refresh the
browser or reopen the companion app if the old placeholder is still visible.

## Graphical configuration

After adding the integration, open an automation or script and choose **Add
condition**. Search for a Temporal Conditions condition. Configure dates using the
date picker, months/seasons/weeks/days using multiple selection, and cycle lengths
using number fields. Save using the normal Home Assistant editor.

Each occurrence stores its own options in the automation or script. Use native
AND, OR, and NOT blocks to combine or invert conditions. These conditions only
check a date when reached; choose a normal automation trigger separately.

For a real screenshot: install in a test instance, add the integration, open the
automation editor, add **Between dates**, fill both dates, enable annual repetition,
and capture the editor with Home Assistant's version recorded. Repeat with month,
season, and day selectors in both English and French. No mockups are included.

## YAML examples

YAML is optional. The same fields are available graphically. Native select
selectors store numeric choices as strings; both string and integer list values
are accepted and validated.

```yaml
condition: temporal_conditions.between_dates
options:
  start_date: "2026-12-01"
  end_date: "2027-01-07"
  annual: true
```

```yaml
condition: temporal_conditions.before_date
options:
  date: "2027-06-01"
  annual: false
  inclusive: false
```

```yaml
condition: temporal_conditions.after_date
options:
  date: "2027-09-01"
  annual: true
  inclusive: true
```

```yaml
condition: temporal_conditions.is_month
options:
  months: [6, 7, 8]
```

```yaml
condition: temporal_conditions.is_season
options:
  seasons: [summer]
  hemisphere: auto
```

```yaml
condition: temporal_conditions.is_week
options:
  weeks: [28, 29, 30]
```

```yaml
condition: temporal_conditions.is_day_of_month
options:
  days: [1, 15]
  include_last_day: true
```

```yaml
condition: temporal_conditions.recurring_period
options:
  anchor_date: "2027-01-01"
  cycle_days: 14
  active_days: 7
```

A complete automation checks a recurring custody week every morning in July:

```yaml
alias: Morning reminder during custody weeks
triggers:
  - trigger: time
    at: "08:00:00"
conditions:
  - condition: temporal_conditions.is_month
    options:
      months: [7]
  - condition: temporal_conditions.recurring_period
    options:
      anchor_date: "2027-01-01"
      cycle_days: 14
      active_days: 7
actions:
  - action: persistent_notification.create
    data:
      message: "Custody week morning reminder"
mode: single
```

Example inversion usable in either a script or an automation:

```yaml
condition: not
conditions:
  - condition: temporal_conditions.is_season
    options:
      seasons: [winter]
      hemisphere: auto
```

## Calendar conventions and validation

- All comparisons use `homeassistant.util.dt.now().date()`, the configured local
  Home Assistant date. UTC midnight and daylight-saving transitions do not define
  a separate day boundary.
- Between-date bounds are inclusive. Equal bounds represent one day. Absolute
  reversed bounds are rejected; annual intervals may cross New Year.
- Annual comparisons use month/day tuples. February 29 is never substituted with
  February 28 or March 1. Select it using a leap year in the date picker.
- Before/after bounds are exclusive unless **Include selected date** is enabled.
  Annual before/after comparisons follow calendar-year ordering.
- Seasons are meteorological: north spring March–May, summer June–August,
  autumn September–November, winter December–February. The south swaps seasons.
  Automatic hemisphere uses configured latitude; exactly zero means north.
- Week numbers follow `date.isocalendar()`, with Monday as the first day. Early
  January and late December can belong to the adjacent ISO year. Week 53 matches
  only dates that actually have ISO week number 53.
- Nonexistent month days never match. Last-day selection handles 28/29/30/31 days.
  Select at least one day or enable **Include last day**.
- Recurring periods count calendar days, with the anchor included. Dates before
  the anchor never match. Require `0 < active_days <= cycle_days`; equal durations
  mean continuously active from the anchor.
- Empty required selections, invalid dates, unknown options/seasons/hemispheres,
  fractions, booleans in numeric fields, and out-of-range values are rejected
  during configuration validation.

## Limitations and removal

These are conditions, not triggers: they do not wake an automation at midnight.
Astronomical seasons, holidays, school vacations, external calendars, time-of-day
ranges, and elapsed entity-state durations are outside version 1.0.

Remove references from automations and scripts before removing the integration.
Delete its entry from **Devices & services**, uninstall its files through HACS or
manually, then restart. No entities or background runtime data need cleanup.

## Development and contribution

Use Python 3.14 and [uv](https://docs.astral.sh/uv/):

```sh
uv sync --frozen
uv run ruff check .
uv run ruff format --check .
uv run pytest --cov-fail-under=95
uv run coverage report --include='*/temporal.py' --fail-under=95
```

Tests run against real Home Assistant Core via its custom-component pytest
fixtures, with frozen dates. They cover setup/unload, duplicate flows, platform
and metadata discovery, selector values, invalid input, scripts, logical
composition, independent condition instances, time zones, and DST boundaries.
The business logic stays pure in `temporal.py`; HA validation and adaptation stay
in `condition.py`. Add deterministic regression tests for behavior changes and
update both translations and the changelog. GitHub Actions also run Hassfest and
HACS validation; see [validation status](docs/validation.md) for what was actually
executed locally and the remaining manual UI acceptance steps.

Licensed under [MIT](LICENSE).
