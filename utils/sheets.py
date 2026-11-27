"""Google Sheets sync through an Apps Script web app.

The script in `scripts/apps_script.gs` exposes a GET that returns all rows and a
POST that upserts by phone number. No Google credentials live in this app.
"""

import json
import threading

import requests


def build_payload(lead: dict) -> dict[str, str]:
    """Everything is stringified so the Apps Script JSON parse is predictable."""
    payload = {}
    for key, value in (lead or {}).items():
        if value is None:
            payload[key] = ""
        elif isinstance(value, float) and value != value:  # NaN
            payload[key] = ""
        else:
            payload[key] = str(value)
    return payload


def sync_lead(lead: dict, web_app_url: str, timeout: int = 15, blocking: bool = False):
    """Upsert one lead. Fire-and-forget unless `blocking` is set."""
    if not web_app_url:
        return None

    payload = build_payload(lead)

    def _send():
        try:
            requests.post(
                web_app_url,
                data=json.dumps(payload),
                headers={"Content-Type": "application/json"},
                timeout=timeout,
            )
        except requests.RequestException as exc:  # pragma: no cover - network
            print(f"[sheets] sync failed: {exc}")

    if blocking:
        _send()
        return None

    thread = threading.Thread(target=_send, daemon=True)
    thread.start()
    return thread


def fetch_leads(web_app_url: str, timeout: int = 15) -> list[dict]:
    """Return every row from the sheet, or an empty list on failure."""
    if not web_app_url:
        return []

    try:
        response = requests.get(web_app_url, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else []
    except (requests.RequestException, ValueError) as exc:
        print(f"[sheets] fetch failed: {exc}")
        return []
