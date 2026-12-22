"""The one money helper: convert between JOD text and integer fils.

1 JOD = 1,000 fils. The database always stores integer fils.
Pages always show JOD with 3 decimals, e.g. 1234500 -> "1,234.500".
"""
import re
from decimal import Decimal

FILS_PER_JOD = 1000

# Arabic-Indic digits (٠-٩) and Arabic separators, so users can type either.
_ARABIC_TO_LATIN = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")

# Digits, optionally a dot and 1 to 3 decimals (fils). No signs, no letters.
_AMOUNT_PATTERN = re.compile(r"^\d+(\.\d{1,3})?$")


def to_fils(text):
    """Turn what the user typed into integer fils.

    "12.5" -> 12500, "1,250.75" -> 1250750, "١٢٫٥" -> 12500.
    Returns None if the text is empty, not a number, zero or negative,
    or has more than 3 decimals.
    """
    if text is None:
        return None
    cleaned = str(text).strip().translate(_ARABIC_TO_LATIN).replace(",", "")
    if not _AMOUNT_PATTERN.match(cleaned):
        return None
    fils = int(Decimal(cleaned) * FILS_PER_JOD)  # Decimal: no float rounding errors
    if fils <= 0:
        return None
    return fils


def format_jod(fils):
    """Turn integer fils into JOD text with 3 decimals: 1234500 -> "1,234.500".

    Negative amounts (for example a loss) keep their minus sign.
    Returns an empty string for None, so a page never shows "None".
    """
    if fils is None:
        return ""
    sign = "-" if fils < 0 else ""
    whole, rest = divmod(abs(int(fils)), FILS_PER_JOD)
    return f"{sign}{whole:,}.{rest:03d}"
