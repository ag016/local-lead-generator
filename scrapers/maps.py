"""Place search via Serper's Google Maps endpoint.

Serper is a paid API with a free trial tier. Using it keeps this project free of
direct Google scraping, which would break both the terms of service and the
parser every few weeks.
"""

import json
import math

import requests

SERPER_PLACES_URL = "https://google.serper.dev/places"
SERPER_SEARCH_URL = "https://google.serper.dev/search"


def haversine_distance(
    first: tuple[float, float] | None, second: tuple[float, float] | None
) -> float:
    if not first or not second:
        return float("inf")
    radius = 6371000
    phi1, phi2 = math.radians(first[0]), math.radians(second[0])
    delta_phi = math.radians(second[0] - first[0])
    delta_lambda = math.radians(second[1] - first[1])
    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    return radius * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def _headers(api_key: str) -> dict[str, str]:
    return {"X-API-KEY": api_key, "Content-Type": "application/json"}


def resolve_center(location: str, api_key: str, timeout: int = 20) -> tuple[float, float] | None:
    try:
        response = requests.post(
            SERPER_PLACES_URL,
            headers=_headers(api_key),
            data=json.dumps({"q": location}),
            timeout=timeout,
        )
        response.raise_for_status()
        places = response.json().get("places", [])
        if places and "latitude" in places[0] and "longitude" in places[0]:
            return float(places[0]["latitude"]), float(places[0]["longitude"])
    except (requests.RequestException, ValueError, KeyError) as exc:
        print(f"[maps] could not resolve {location}: {exc}")
    return None


def scrape_maps(
    location: str,
    radius: int,
    queries: list[str],
    api_key: str,
    timeout: int = 20,
) -> list[dict]:
    """Return places near `location` matching any of `queries`."""
    if not api_key:
        raise ValueError("A Serper API key is required for Google Maps search")

    center = resolve_center(location, api_key, timeout)
    results: list[dict] = []
    seen = set()

    for query_type in queries:
        query = f"{query_type} in {location}"
        print(f"[maps] searching: {query}")
        try:
            response = requests.post(
                SERPER_PLACES_URL,
                headers=_headers(api_key),
                data=json.dumps({"q": query, "num": 100}),
                timeout=timeout,
            )
            response.raise_for_status()
            places = response.json().get("places", [])
        except (requests.RequestException, ValueError) as exc:
            print(f"[maps] query failed ({query_type}): {exc}")
            continue

        for place in places:
            coords = None
            if "latitude" in place and "longitude" in place:
                coords = (float(place["latitude"]), float(place["longitude"]))

            if center and coords and haversine_distance(center, coords) > radius * 1.5:
                continue

            name = place.get("title", "").strip()
            phone = place.get("phoneNumber", "").strip()
            key = (name.lower(), phone)
            if not name or key in seen:
                continue
            seen.add(key)

            photos = []
            if place.get("thumbnailUrl"):
                photos.append(place["thumbnailUrl"])

            results.append(
                {
                    "Name": name,
                    "Type": query_type,
                    "Phone": phone,
                    "Website": place.get("website", "").strip(),
                    "Address": place.get("address", location).strip(),
                    "Photo_URLs": photos,
                    "Source": "Google Maps",
                }
            )

    return results
