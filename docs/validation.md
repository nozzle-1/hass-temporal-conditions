# API research and validation

## Supported baseline

The supported minimum is **Home Assistant Core 2026.3.2** with Python **3.14.2+**.
The development lock uses `pytest-homeassistant-custom-component==0.13.318`, whose
published metadata pins exactly that Core version. Tests were executed on Python
3.14.8. The HACS minimum follows this verified baseline.

This support minimum is deliberately distinguished from the first historical
appearance of parts of the API: tagged `2025.12.0` already has `Condition` and
`async_get_conditions`, and `2026.1.0` has `ConditionChecker`. Earlier versions
have not been certified by this project's test suite and are not advertised as
supported. In particular, do not infer a support minimum from a recent blog post
or the moving development documentation.

Sources inspected:

- [Official developer documentation](https://contributors.home-assistant.io/core/integrations/triggers-and-conditions/)
- [Core 2026.3.2 condition helper](https://github.com/home-assistant/core/blob/2026.3.2/homeassistant/helpers/condition.py)
- [Core 2026.3.0 native sun condition](https://github.com/home-assistant/core/blob/2026.3.0/homeassistant/components/sun/condition.py)
- [Core 2026.3.2 integration loader](https://github.com/home-assistant/core/blob/2026.3.2/homeassistant/loader.py)
- [Core 2026.3.2 condition metadata validator](https://github.com/home-assistant/core/blob/2026.3.2/script/hassfest/conditions.py)
- [Core 2026.3.2 automation feature gating](https://github.com/home-assistant/core/blob/2026.3.2/homeassistant/components/automation/__init__.py)
- [Core 2025.12.0 condition helper](https://github.com/home-assistant/core/blob/2025.12.0/homeassistant/helpers/condition.py)
- [Core 2026.1.0 condition helper](https://github.com/home-assistant/core/blob/2026.1.0/homeassistant/helpers/condition.py)
- [Matching frontend platform-condition editor](https://github.com/home-assistant/frontend/blob/20260312.0/src/panels/config/automation/condition/types/ha-automation-condition-platform.ts)
- [Matching frontend condition picker](https://github.com/home-assistant/frontend/blob/20260312.0/src/panels/config/automation/add-automation-element-dialog.ts)
- [Test plugin release metadata](https://pypi.org/project/pytest-homeassistant-custom-component/0.13.318/)

## Implementation decisions

The published baseline calls `async_get_checker()` to obtain a callable accepting
`ConditionCheckParams`. Current development documentation instead describes a
base class calling `_async_check()` directly and uses a different validation
library. This integration implements the published checker method, returning its
own `_async_check` method. It uses Voluptuous and Home Assistant validators from
the published baseline, without monkey patches or private frontend access.

The platform loader discovers `condition.py` automatically when the integration
is set up. `async_get_conditions()` maps relative keys to concrete classes.
`conditions.yaml` is loaded through native metadata discovery. Translations use
`conditions` for condition text and `selector` for option labels; icons use
`conditions.<key>.condition`. Numeric multiselect values are strings in the UI
and are normalized to integers during validation. No target is accepted because
these conditions do not act on entities.

The baseline's experimental-condition filter uses an explicit list of Core
domains; `temporal_conditions` is not gated by that list. Backend metadata
discovery is tested with the default Labs settings. The matching frontend source also confirms that it subscribes to platform
descriptions and renders fields with native selectors and translated labels.
A manual browser check is still needed before claiming full visual acceptance in a particular release.

[Clockwork](https://github.com/mutilator/Clockwork/blob/main/custom_components/clockwork/binary_sensor.py)
was inspected as a calendar-feature reference. It uses binary sensors and time
subscriptions, which are outside this project's requirements.
[Spook's setup](https://github.com/frenck/spook/blob/main/custom_components/spook/__init__.py)
was inspected as a custom-integration lifecycle reference. Its additional platform,
frontend, service, and background features are not required here. Neither project
is a dependency and no implementation code was copied from them.

## Distribution

[HACS integration publishing](https://hacs.dev/docs/publish/integration/) remains
the documented mechanism used here: one integration directory, a versioned
manifest with repository metadata, and `hacs.json` with the tested support floor.
The owner and URLs come from this repository's actual `origin` remote:
`https://github.com/nozzle-1/hass-temporal-conditions.git`.

The HACS workflow excludes only `brands`, since a Brands submission is external
to this repository and must be completed before public catalog submission. It
does not skip integration or manifest checks. HACS default-catalog inclusion,
a GitHub release, and Brands submission have not been performed.

## Locally executed checks

- **134 passing tests** against real Home Assistant Core 2026.3.2, using its custom-component
  fixtures: setup, unload/reload, singleton/concurrent flows, discovery of all
  eight conditions and their native metadata, validation, scripts, automations,
  native AND/OR/NOT, independent instances, local dates, and DST boundaries.
- Coverage with branch measurement: 100% of business logic and integration code.
- Ruff lint and format checks.
- Official Hassfest from the Core 2026.3.2 source archive, all integration
  validators: **1 integration, 0 invalid integrations**.

To reproduce Hassfest with that source checkout and the project's virtualenv:

```sh
PATH="$PWD/.venv/bin:$PATH" PYTHONPATH=/path/to/core-2026.3.2 \
  uv run python -m script.hassfest \
  --integration-path custom_components/temporal_conditions --action validate
```

The GitHub HACS action has not been run locally: it requires the GitHub action
context and remote repository checks. Docker is installed on the development
machine but its daemon was unavailable. The configured CI workflows must run on
GitHub before treating remote distribution validation as successful.

## Manual release acceptance still required

No existing user Home Assistant installation was modified. A browser session
against a deployed instance has not been checked, and no functional screenshots
are claimed. Before publishing 1.0.0:

1. Install in a disposable Home Assistant instance at the supported baseline.
2. Add the integration through Settings; confirm adding it twice is prevented.
3. Open an automation and a script. Verify all eight conditions appear and each
   can be configured, saved, reopened, and tested entirely in the visual editor.
4. Check month/season labels and all field descriptions in English and French.
5. Save an annual December–January interval, a leap-day interval, a last-day
   condition, and a recurring cycle. Confirm invalid configurations are rejected.
6. Capture real editor screenshots as described in the README and record the
   exact Core/frontend versions. Repeat on any newer release to be advertised.
7. Run the GitHub workflows and complete external publishing prerequisites.
