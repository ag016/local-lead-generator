"""Outreach links.

The message is a template with named placeholders. Keeping it in configuration
means the code stays neutral and the operator writes their own pitch.
"""

import urllib.parse

from utils.phone import normalise_phone


def first_name(owner: str | None) -> str:
    """Pull a usable first name out of an owner string.

    Handles "Dr. Ada Lovelace", "Ada Lovelace" and junk like "Not Found".
    """
    if not owner:
        return ""
    cleaned = str(owner).strip()
    if not cleaned or cleaned.lower() in {"not found", "unknown", "n/a", "none"}:
        return ""

    for prefix in ("Dr.", "Dr ", "Mr.", "Mrs.", "Ms.", "Prof."):
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):].strip()
            break

    parts = [part for part in cleaned.split() if part]
    if not parts:
        return ""
    candidate = parts[0]
    return candidate if candidate[:1].isupper() else ""


def build_message(
    template: str,
    owner: str | None = None,
    business: str | None = None,
    niche: str | None = None,
    location: str | None = None,
    topic: str | None = None,
    sender: str | None = None,
) -> str:
    values = {
        "owner": first_name(owner) or "there",
        "business": (business or "your business").strip(),
        "niche": (niche or "local").strip(),
        "location": (location or "your area").strip(),
        "topic": (topic or "working together").strip(),
        "sender": (sender or "").strip(),
    }
    try:
        return template.format(**values)
    except (KeyError, IndexError, ValueError):
        # A malformed template should not break the table; fall back to a plain message.
        return (
            f"Hi {values['owner']}, I came across {values['business']} and wanted "
            f"to ask about {values['topic']}."
        )


def build_whatsapp_link(
    phone: str,
    message: str,
    default_country_code: str = "1",
) -> str:
    number = normalise_phone(phone, default_country_code)
    if not number:
        return ""
    return f"https://wa.me/{number}?text={urllib.parse.quote(message)}"


def build_outreach_link(
    phone: str,
    owner: str | None,
    business: str | None,
    template: str,
    niche: str | None = None,
    location: str | None = None,
    topic: str | None = None,
    sender: str | None = None,
    default_country_code: str = "1",
) -> str:
    message = build_message(
        template,
        owner=owner,
        business=business,
        niche=niche,
        location=location,
        topic=topic,
        sender=sender,
    )
    return build_whatsapp_link(phone, message, default_country_code)
