"""Tests for the forecast formulas in app/analytics.py (Phase 4)."""
import pytest

from app.analytics import backtest_errors, forecast, linear_trend, moving_average


def test_plan_check_value():
    # CLAUDE.md: expenses 1,800 / 1,850 / 1,920.5 JOD give 1,856.833
    result = forecast([1_800_000, 1_850_000, 1_920_500])
    assert result["method"] == "moving_average"
    assert round(result["predicted"]) == 1_856_833
    assert result["lower"] is None and result["upper"] is None   # no back-test yet


@pytest.mark.parametrize("values", [[], [100], [100, 200]])
def test_fewer_than_3_months_gives_none(values):
    assert forecast(values) is None
    assert moving_average(values) is None


def test_moving_average_uses_last_3_only():
    assert moving_average([999, 10, 20, 30]) == 20


def test_linear_trend_continues_the_line():
    assert linear_trend([100, 110, 120, 130]) == pytest.approx(140)
    assert linear_trend([5]) is None


def test_backtest_errors_are_actual_minus_forecast():
    # month 4 (40) forecast from 10, 20, 30 = 20 -> error 20
    assert backtest_errors(moving_average, [10, 20, 30, 40]) == [20]


def test_under_6_months_uses_moving_average_only():
    result = forecast([100, 110, 120, 130, 140])        # steady rise, only 5 months
    assert result["method"] == "moving_average"


def test_6_months_steady_rise_picks_linear_trend():
    result = forecast([100, 110, 120, 130, 140, 150])
    assert result["method"] == "linear_trend"
    assert result["predicted"] == pytest.approx(160)


def test_flat_but_noisy_picks_moving_average():
    values = [1000, 1200, 900, 1100, 1000, 1150, 950, 1050]
    result = forecast(values)
    assert result["method"] == "moving_average"
    assert result["mae"] is not None


def test_range_is_plus_minus_one_std_of_errors():
    import numpy as np
    values = [1000, 1200, 900, 1100, 1000]
    result = forecast(values)
    errors = backtest_errors(moving_average, values)
    spread = float(np.std(errors))
    assert result["lower"] == pytest.approx(result["predicted"] - spread)
    assert result["upper"] == pytest.approx(result["predicted"] + spread)
    assert result["mae"] == pytest.approx(np.mean(np.abs(errors)))


def test_never_negative():
    result = forecast([300, 200, 100, 0, 0, 0])
    assert result["predicted"] >= 0 and result["lower"] >= 0
