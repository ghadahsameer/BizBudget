"""Tests for the budget formulas in app/analytics.py (no web, no database)."""
import pytest

from app.analytics import alert_level, percent_used


def test_percent_used():
    assert percent_used(750_000, 1_000_000) == 75
    assert percent_used(0, 1_000_000) == 0
    assert percent_used(1_500_000, 1_000_000) == 150


@pytest.mark.parametrize("planned", [0, None])
def test_percent_used_returns_none_instead_of_dividing_by_zero(planned):
    assert percent_used(500, planned) is None


@pytest.mark.parametrize("spent, expected", [
    (0, None),
    (749_999, None),        # just under 75%
    (750_000, "warning"),   # exactly 75%
    (899_999, "warning"),
    (900_000, "critical"),  # exactly 90%
    (999_999, "critical"),
    (1_000_000, "exceeded"),  # exactly 100%
    (2_000_000, "exceeded"),
])
def test_alert_levels_75_90_100(spent, expected):
    assert alert_level(spent, 1_000_000) == expected


def test_alert_level_uses_custom_percentages():
    assert alert_level(500, 1000, warning_pct=50, critical_pct=80) == "warning"
    assert alert_level(800, 1000, warning_pct=50, critical_pct=80) == "critical"


def test_alert_level_none_when_no_budget():
    assert alert_level(500, 0) is None
