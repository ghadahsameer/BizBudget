"""Formulas only: no Flask, no database. Easy to test on their own.

Money is always in fils (integers). Functions return None instead of
dividing by zero.
"""
import numpy as np

# Alert levels, from lowest to highest.
ALERT_LEVELS = ("warning", "critical", "exceeded")


def percent_used(spent_fils, planned_fils):
    """How much of the budget is used, in percent (e.g. 76.5). None if planned is 0."""
    if not planned_fils:
        return None
    return spent_fils * 100 / planned_fils


def alert_level(spent_fils, planned_fils, warning_pct=75, critical_pct=90):
    """None, 'warning' (75%+), 'critical' (90%+) or 'exceeded' (100%+).

    Compares with whole numbers (spent * 100 >= planned * pct), so there
    are no rounding surprises at exactly 75%.
    """
    if not planned_fils:
        return None
    used = spent_fils * 100
    if used >= planned_fils * 100:
        return "exceeded"
    if used >= planned_fils * critical_pct:
        return "critical"
    if used >= planned_fils * warning_pct:
        return "warning"
    return None


# ---------------------------------------------------------------------------
# KPIs (proposal section 9.1)
# ---------------------------------------------------------------------------

def ratio_percent(part, whole):
    """part / whole * 100, or None ("not available") when whole is 0."""
    if not whole:
        return None
    return part * 100 / whole


def net_profit_margin(income_fils, expense_fils):
    """Net result / total income * 100."""
    return ratio_percent(income_fils - expense_fils, income_fils)


def expense_ratio(income_fils, expense_fils):
    """Total expenses / total income * 100."""
    return ratio_percent(expense_fils, income_fils)


def variance(actual_fils, planned_fils):
    """(actual - planned in fils, the same as % of planned). Positive = over budget."""
    difference = actual_fils - planned_fils
    return difference, ratio_percent(difference, planned_fils)


def adherence_rate(pairs):
    """Categories within budget / categories with a budget * 100.
    `pairs` = [(spent_fils, planned_fils), ...], one per budgeted category."""
    within = sum(1 for spent, planned in pairs if spent <= planned)
    return ratio_percent(within, len(pairs))


# ---------------------------------------------------------------------------
# Forecast (Phase 4)
#
# `values` = monthly totals in fils, oldest first, one per month with no gaps
# (a month with no transactions counts as 0). The forecast is for the month
# right after the last value.
# ---------------------------------------------------------------------------

MA_MONTHS = 3        # moving average needs at least 3 months
TREND_MONTHS = 6     # linear trend is only tried with 6+ months


def moving_average(values, window=MA_MONTHS):
    """Average of the last `window` months, or None if there are fewer."""
    if len(values) < window:
        return None
    return float(np.mean(values[-window:]))


def linear_trend(values):
    """Fit a straight line through the months and read it one month ahead.
    None with fewer than 2 months (a line needs 2 points)."""
    if len(values) < 2:
        return None
    x = np.arange(len(values))
    slope, intercept = np.polyfit(x, values, 1)
    return float(intercept + slope * len(values))


def backtest_errors(method, values, start=MA_MONTHS):
    """One-step back-test: for each month from `start` on, forecast it from the
    months before it and keep the error (actual - forecast)."""
    return [values[i] - method(values[:i]) for i in range(start, len(values))]


def forecast(values):
    """Forecast next month's total.

    - Fewer than 3 months: None (not enough data).
    - 3+ months: 3-month moving average.
    - 6+ months: also a linear trend; both are back-tested on the same months
      and the one with the lower MAE (mean absolute error) wins. A tie keeps
      the moving average.
    - Range: forecast +/- 1 standard deviation of the winner's back-test
      errors (lower end never below 0). None if there are no errors yet.

    Returns {"method", "predicted", "lower", "upper", "mae"}; amounts in fils
    (floats, round when saving).
    """
    if len(values) < MA_MONTHS:
        return None

    candidates = {"moving_average": moving_average}
    if len(values) >= TREND_MONTHS:
        candidates["linear_trend"] = linear_trend

    results = {}
    for name, method in candidates.items():
        errors = backtest_errors(method, values)
        mae = float(np.mean(np.abs(errors))) if errors else None
        results[name] = (mae, errors, method(values))

    # Lower MAE wins; dicts keep insertion order, so a tie keeps moving_average.
    best = min(results, key=lambda name: results[name][0] if results[name][0] is not None else 0)
    mae, errors, predicted = results[best]

    if errors:
        spread = float(np.std(errors))
        lower, upper = max(predicted - spread, 0.0), predicted + spread
    else:
        lower = upper = None
    return {"method": best, "predicted": max(predicted, 0.0), "lower": lower,
            "upper": upper, "mae": mae}


# ---------------------------------------------------------------------------
# Forecast evaluation (proposal section 9.2)
# ---------------------------------------------------------------------------

def naive(values):
    """Baseline: next month equals last month."""
    return float(values[-1]) if values else None


def mae_mape(method, values, start=MA_MONTHS):
    """(MAE in fils, MAPE in %) of one-step forecasts from month `start` on.
    MAPE skips months whose real total is 0. None when there is nothing to test."""
    errors = backtest_errors(method, values, start)
    if not errors:
        return None, None
    mae = float(np.mean(np.abs(errors)))
    percents = [abs(error) * 100 / actual
                for error, actual in zip(errors, values[start:]) if actual]
    return mae, float(np.mean(percents)) if percents else None


def evaluate_forecast(values):
    """{method name: (MAE, MAPE)}, all methods tested on the same months."""
    methods = {"naive": naive, "moving_average": moving_average,
               "linear_trend": linear_trend}
    return {name: mae_mape(method, values) for name, method in methods.items()}
