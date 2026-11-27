"""Search the web for listicles and business pages, then extract businesses.

This source needs a Gemini key: turning arbitrary article text into structured
records is exactly what a language model is good at. The Maps source does not.
"""

import json
import re
import time
import urllib.parse

import requests

SERPER_SEARCH_URL = "https://google.serper.dev/search"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def search_links(
    location: str,
    queries: list[str],
    api_key: str,
    blocked_domains: list[str],
    per_query: int = 10,
    timeout: int = 20,
) -> list[str]:
    """Return unique, non-blocked result links for the query variations."""
    links: list[str] = []
    domains = set()

    for query_type in queries:
        variations = [
            f"top {query_type} in {location}",
            f"best {query_type} {location} reviews",
            f"award winning {query_type} {location}",
        ]

        for query in variations:
            try:
                response = requests.post(
                    SERPER_SEARCH_URL,
                    headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
                    data=json.dumps({"q": query, "num": per_query}),
                    timeout=timeout,
                )
                response.raise_for_status()
                organic = response.json().get("organic", [])
            except (requests.RequestException, ValueError) as exc:
                print(f"[search] query failed ({query}): {exc}")
                continue

            for result in organic:
                href = result.get("link")
                if not href or not href.startswith("http"):
                    continue
                if "google.com" in href:
                    continue
                if any(blocked in href.lower() for blocked in blocked_domains):
                    continue

                domain = urllib.parse.urlparse(href).netloc
                if domain in domains:
                    continue
                domains.add(domain)
                links.append(href)

    return links


def fetch_article(url: str, timeout: int = 15) -> str:
    try:
        import cloudscraper

        scraper = cloudscraper.create_scraper(
            browser={"browser": "chrome", "platform": "windows", "mobile": False}
        )
        response = scraper.get(url, headers=HEADERS, timeout=timeout)
        response.raise_for_status()
        return response.text
    except Exception as exc:  # noqa: BLE001 - one bad page must not stop the batch
        print(f"[search] could not read {url}: {exc}")
        return ""


def extract_businesses(
    text: str,
    query_type: str,
    source_url: str,
    api_key: str,
    model: str = "gemini-2.5-flash",
    max_chars: int = 80000,
) -> list[dict]:
    """Ask Gemini to pull business records out of a page."""
    if not text or len(text) < 100 or not api_key:
        return []

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.extract()
    readable = re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()[:max_chars]

    prompt = (
        "Extract every distinct business from the page below. The page may be a "
        "list article, a directory, or a single business's own website.\n\n"
        f"The reader is looking for: {query_type}\n"
        f"Page URL: {source_url}\n\n"
        "Return only a JSON array. Each item:\n"
        '{"Name": "", "Phone": "", "Website": "", "Address": ""}\n'
        "Use an empty string when a field is not stated. No commentary, no fences.\n\n"
        f"Page text:\n{readable}"
    )

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=model, contents=prompt)
        output = (response.text or "").strip()
        if output.startswith("```"):
            output = output.strip("`")
            if output.startswith("json"):
                output = output[4:]
        records = json.loads(output)
    except Exception as exc:  # noqa: BLE001 - extraction is best-effort
        print(f"[search] extraction failed for {source_url}: {exc}")
        return []

    formatted = []
    for record in records if isinstance(records, list) else []:
        name = str(record.get("Name", "")).strip()
        if not name:
            continue
        formatted.append(
            {
                "Name": name,
                "Type": query_type,
                "Phone": str(record.get("Phone", "") or "").strip(),
                "Website": str(record.get("Website", "") or "").strip(),
                "Address": str(record.get("Address", "") or "").strip(),
                "Photo_URLs": [],
                "Source": f"Web ({source_url})",
            }
        )
    return formatted


def scrape_web_articles(
    location: str,
    queries: list[str],
    api_key: str,
    gemini_api_key: str,
    blocked_domains: list[str],
    model: str = "gemini-2.5-flash",
    max_pages: int = 10,
    pause_seconds: float = 2.0,
) -> list[dict]:
    if not gemini_api_key:
        raise ValueError("Web search extraction needs a Gemini API key")

    links = search_links(location, queries, api_key, blocked_domains)
    print(f"[search] reading {min(len(links), max_pages)} of {len(links)} pages")

    results: list[dict] = []
    for url in links[:max_pages]:
        html = fetch_article(url)
        if not html:
            continue
        for query_type in queries:
            results.extend(
                extract_businesses(
                    html, query_type, url, gemini_api_key, model=model
                )
            )
        time.sleep(pause_seconds)

    seen = set()
    unique = []
    for record in results:
        key = record["Name"].strip().lower()
        if key and key not in seen:
            seen.add(key)
            unique.append(record)
    return unique
