"""Detect common advertising and analytics tags on a website.

The presence of a Meta Pixel or a Google tag is a strong signal that a business
already spends money on acquisition. It is a signal, not proof.
"""


import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}

META_SIGNATURES = ("fbevents.js", "connect.facebook.net", "fbq(")
GOOGLE_SIGNATURES = ("googletagmanager.com", "gtag(", "gtm-")


def detect_ad_tech(html: str) -> dict[str, object]:
    lowered = (html or "").lower()

    has_meta = any(signature in lowered for signature in META_SIGNATURES)
    has_google = any(signature in lowered for signature in GOOGLE_SIGNATURES)

    labels = []
    if has_meta:
        labels.append("Meta Pixel")
    if has_google:
        labels.append("Google tag")

    return {
        "has_meta_pixel": has_meta,
        "has_google_tag": has_google,
        "label": " + ".join(labels) if labels else "None",
    }


def check_ad_tech(url: str, timeout: int = 10) -> dict[str, object]:
    """Fetch a URL and return its detected tags.

    Never raises: a failed fetch is reported as an unknown result rather than
    dropping the lead.
    """
    if not url or str(url).lower() in {"nan", "none"}:
        return {"has_meta_pixel": False, "has_google_tag": False, "label": "No website"}

    if not str(url).startswith("http"):
        url = f"https://{url}"

    try:
        response = requests.get(url, headers=HEADERS, timeout=timeout)
        result = detect_ad_tech(response.text)
        if result["label"] == "None":
            result["label"] = "None found"
        return result
    except requests.RequestException:
        return {
            "has_meta_pixel": False,
            "has_google_tag": False,
            "label": "Could not load",
        }
