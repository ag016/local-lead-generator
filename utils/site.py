"""Fetch a business website once and pull every signal out of it."""


import requests

from utils.scrape import (
    detect_premium,
    extract_emails,
    extract_instagram,
    extract_owner,
    find_about_link,
    page_text,
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def fetch_site(url: str, timeout: int = 10) -> str:
    if not url:
        return ""
    if not str(url).startswith("http"):
        url = f"https://{url}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.RequestException:
        return ""


def enrich_from_html(html: str, premium_keywords: list[str], base_url: str = "") -> dict:
    if not html:
        return {
            "Owner": "",
            "Instagram": "",
            "Emails": [],
            "Premium": "Unknown",
        }

    text = page_text(html)
    owner = extract_owner(text)

    # Owner is often only on the About page.
    if not owner:
        about_url = find_about_link(html, base_url)
        if about_url:
            about_html = fetch_site(about_url)
            if about_html:
                owner = extract_owner(page_text(about_html))

    return {
        "Owner": owner or "",
        "Instagram": extract_instagram(html) or "",
        "Emails": extract_emails(html),
        "Premium": detect_premium(text, premium_keywords),
    }


def enrich_website(url: str, premium_keywords: list[str], timeout: int = 10) -> dict:
    html = fetch_site(url, timeout)
    return enrich_from_html(html, premium_keywords, base_url=url)
