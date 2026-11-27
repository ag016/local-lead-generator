"""Parsing helpers.

These functions take text or HTML and return data. Network calls live in the
callers so everything here can be tested without a browser or a live site.
"""

import re

from bs4 import BeautifulSoup

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

TITLE_PATTERN = (
    r"(?:Owner|Founder|Co-Founder|Founded(?:\s+by)?|CEO|Director|Principal|Partner|"
    r"Doctor|Dentist|Head of|Managing Director)"
)

NAME = r"([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)"


def soup_from_html(html: str) -> BeautifulSoup:
    return BeautifulSoup(html or "", "html.parser")


def page_text(html: str) -> str:
    soup = soup_from_html(html)
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.extract()
    return re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()


def extract_owner(text: str) -> str | None:
    """Find a plausible owner name in page text. Heuristic, not authoritative."""
    if not text:
        return None

    doctors = re.findall(r"Dr\.?\s+" + NAME, text)
    if doctors:
        return f"Dr. {doctors[0]}"

    names = re.findall(TITLE_PATTERN + r"[:\s\-–]+" + NAME, text)
    for name in names:
        if name.lower() in {"of", "and", "the", "our", "a", "an"}:
            continue
        return name

    return None


def find_about_link(html: str, base_url: str = "") -> str | None:
    soup = soup_from_html(html)
    for anchor in soup.find_all("a", href=True):
        label = anchor.get_text(" ", strip=True).lower()
        if any(word in label for word in ("about", "team", "our story", "staff", "people")):
            href = anchor["href"]
            if href.startswith("http"):
                return href
            if base_url:
                return base_url.rstrip("/") + "/" + href.lstrip("/")
    return None


def extract_instagram(html: str) -> str | None:
    soup = soup_from_html(html)
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if "instagram.com" not in href:
            continue
        if "/p/" in href or "/reel/" in href:
            continue
        path = href.split("instagram.com/")[-1].split("?")[0].strip("/")
        handle = path.split("/")[0]
        if handle and handle not in {"accounts", "explore", "p"}:
            return f"@{handle}"
    return None


def extract_emails(html: str) -> list[str]:
    soup = soup_from_html(html)
    found = set()

    for match in EMAIL_PATTERN.findall(soup.get_text(" ")):
        if match.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
            continue
        found.add(match)

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if href.startswith("mailto:"):
            address = href.replace("mailto:", "").split("?")[0].strip()
            if address:
                found.add(address)

    return sorted(found)


def detect_premium(text: str, keywords: list[str]) -> str:
    """Return 'Premium', 'Standard' or 'Unknown' from keyword density."""
    if not text:
        return "Unknown"
    lowered = text.lower()
    hits = sum(1 for keyword in keywords if keyword.lower() in lowered)
    if hits >= 2:
        return "Premium"
    if hits == 1:
        return "Emerging"
    return "Standard"


def ad_library_url(business_name: str) -> str:
    if not business_name:
        return ""
    query = business_name.strip().replace(" ", "%20")
    return (
        "https://www.facebook.com/ads/library/?active_status=all&ad_type=all"
        f"&q={query}&search_type=keyword_unordered&media_type=all"
    )
