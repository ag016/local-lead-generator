import json

from enrichment.scoring import heuristic_score, score_lead
from enrichment.scoring_prompt import build_prompt


def test_heuristic_score_adds_observable_signals():
    lead = {
        "Website": "https://example.com",
        "Instagram": "@example",
        "Ad Tech": "Meta Pixel",
        "Visual Score": 8,
        "Owner": "Sam Rivera",
    }
    score, reason = heuristic_score(lead)
    assert score == 95
    assert "ad tags" in reason


def test_heuristic_score_is_bounded():
    empty_score, _ = heuristic_score({})
    assert empty_score == 0

    overloaded = {
        "Website": "https://example.com",
        "Instagram": "@example",
        "Ad Tech": "Meta Pixel + Google tag",
        "Visual Score": 10,
        "Owner": "Sam",
    }
    score, _ = heuristic_score(overloaded)
    assert score == 100


def test_heuristic_score_ignores_unscored_visuals():
    score, _ = heuristic_score({"Visual Score": "N/A"})
    assert score == 0


def test_prompt_includes_signals_and_the_output_contract():
    prompt = build_prompt(
        {"Name": "Northside", "Website": "https://example.com", "Ad Tech": "Meta Pixel"},
        "Rate the business.",
    )
    assert "Northside" in prompt
    assert "Meta Pixel" in prompt
    assert '"score"' in prompt
    json.dumps(prompt)  # must be serialisable, no stray objects


def test_score_lead_without_a_key_uses_the_heuristic():
    score, reason = score_lead({"Website": "https://example.com"}, "rubric", "")
    assert score == 15
    assert "website" in reason
