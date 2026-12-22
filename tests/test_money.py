"""Tests for the one money helper (app/money.py)."""
import pytest

from app.money import format_jod, to_fils


@pytest.mark.parametrize("typed, fils", [
    ("12.5", 12500),
    ("5.3", 5300),        # 5 JOD and 30 qirsh
    ("5.03", 5030),       # 5 JOD and 3 qirsh
    ("5.003", 5003),      # 5 JOD and 3 fils
    ("0.001", 1),
    ("1,250.75", 1250750),
    (" 7 ", 7000),
    ("١٢٫٥", 12500),      # Arabic-Indic digits
])
def test_to_fils_accepts_valid_amounts(typed, fils):
    assert to_fils(typed) == fils


@pytest.mark.parametrize("typed", [
    None, "", "   ", "abc", "-5", "0", "0.000", "1.2345", "1e3", "NaN", "12.", ".5",
])
def test_to_fils_rejects_bad_amounts(typed):
    assert to_fils(typed) is None


@pytest.mark.parametrize("fils, shown", [
    (1234500, "1,234.500"),
    (1856833, "1,856.833"),   # forecast check value from CLAUDE.md
    (5300, "5.300"),
    (1, "0.001"),
    (0, "0.000"),
    (-2500, "-2.500"),        # a loss keeps its minus sign
])
def test_format_jod(fils, shown):
    assert format_jod(fils) == shown


def test_format_jod_none_shows_nothing():
    assert format_jod(None) == ""


def test_round_trip():
    assert format_jod(to_fils("1,920.5")) == "1,920.500"


def test_jod_template_filter(client):
    # The filter is registered in create_app(), so pages can use {{ x | jod }}.
    env = client.application.jinja_env
    assert env.from_string("{{ x | jod }}").render(x=1920500) == "1,920.500"
