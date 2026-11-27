"""Phone number helpers.

Numbers come out of scraped pages in every format imaginable. We keep the
normalisation deliberately simple: strip everything that is not a digit, drop an
international prefix or a leading zero, and prepend the configured country code
when the result looks like a local number.
"""

import re

# Lengths that are usually local subscriber numbers when a country code is absent.
LOCAL_LENGTHS = {7, 8, 9, 10}


def digits_only(raw: str) -> str:
    return re.sub(r"\D", "", str(raw or ""))


def normalise_phone(raw: str, default_country_code: str = "1") -> str:
    """Return an E.164-ish digit string, or an empty string if unusable."""
    digits = digits_only(raw)
    if not digits:
        return ""

    country = digits_only(default_country_code)

    # 00 international prefix
    if digits.startswith("00"):
        digits = digits[2:]

    # Already carries the country code
    if country and digits.startswith(country) and len(digits) > max(LOCAL_LENGTHS):
        return digits

    # Local trunk prefix
    if digits.startswith("0"):
        digits = digits.lstrip("0")

    if len(digits) in LOCAL_LENGTHS and country:
        return f"{country}{digits}"

    return digits
