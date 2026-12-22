"""Formulas only: no Flask, no database. Easy to test on their own.

Money is always in fils (integers). Functions return None instead of
dividing by zero.
"""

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
