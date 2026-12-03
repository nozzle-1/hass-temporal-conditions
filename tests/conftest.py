"""Fixtures using real Home Assistant with custom integration loading enabled."""

import pytest


@pytest.fixture(autouse=True)
def custom_integrations(enable_custom_integrations):
    """Allow the integration under test to load from custom_components."""
    yield
