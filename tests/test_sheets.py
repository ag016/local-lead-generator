import math

from utils.sheets import build_payload, fetch_leads, sync_lead


def test_payload_stringifies_everything():
    payload = build_payload({"Phone": 14155550123, "Score": 87, "Notes": None})
    assert payload == {"Phone": "14155550123", "Score": "87", "Notes": ""}


def test_payload_turns_nan_into_empty_string():
    payload = build_payload({"Score": math.nan})
    assert payload["Score"] == ""


def test_sync_is_a_noop_without_a_url():
    assert sync_lead({"Phone": "1"}, "") is None


def test_fetch_returns_empty_without_a_url():
    assert fetch_leads("") == []
