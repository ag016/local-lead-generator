"""The optional Gemini paths must keep working, and must keep failing softly.

Every test here stubs `google.genai`, so the suite never needs a key or network.
"""

import sys
import types
from types import SimpleNamespace

import enrichment.visual as visual
from config.settings import get_settings
from enrichment.scoring import heuristic_score, score_lead
from scrapers.web_search import extract_businesses

LEAD = {"Name": "Northside Studio", "Website": "https://northside.example"}


class FakeModels:
    def __init__(self, text=None, error=None):
        self.text = text
        self.error = error
        self.calls = []

    def generate_content(self, model, contents):
        self.calls.append({"model": model, "contents": contents})
        if self.error:
            raise self.error
        return SimpleNamespace(text=self.text)


def install_fake_genai(monkeypatch, text=None, error=None):
    """Replace the lazily imported `google.genai` module with a recorder."""
    models = FakeModels(text=text, error=error)
    captured = {}

    class FakeClient:
        def __init__(self, api_key=None):
            captured["api_key"] = api_key
            self.models = models

    module = types.ModuleType("google.genai")
    module.Client = FakeClient
    package = types.ModuleType("google")
    package.genai = module
    monkeypatch.setitem(sys.modules, "google", package)
    monkeypatch.setitem(sys.modules, "google.genai", module)
    return models, captured


def test_ai_is_enabled_by_a_key_and_off_without_one(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert get_settings().ai_enabled is False
    assert get_settings({"gemini_api_key": "test-key"}).ai_enabled is True


def test_score_lead_calls_gemini_with_the_rubric_and_parses_the_score(monkeypatch):
    models, captured = install_fake_genai(
        monkeypatch, text='{"score": 82, "reasoning": "runs ads and posts often"}'
    )

    score, reason = score_lead(LEAD, "Rate the investment signals.", "test-key", "gemini-test")

    assert (score, reason) == (82, "runs ads and posts often")
    assert captured["api_key"] == "test-key"
    assert models.calls[0]["model"] == "gemini-test"
    prompt = models.calls[0]["contents"]
    assert "Rate the investment signals." in prompt
    assert "Northside Studio" in prompt


def test_score_lead_reads_fenced_json_and_clamps_out_of_range_scores(monkeypatch):
    install_fake_genai(monkeypatch, text='```json\n{"score": 150, "reasoning": "hot"}\n```')
    assert score_lead(LEAD, "rubric", "test-key")[0] == 100

    install_fake_genai(monkeypatch, text='```\n{"score": -4, "reasoning": "cold"}\n```')
    assert score_lead(LEAD, "rubric", "test-key")[0] == 0


def test_score_lead_falls_back_when_the_model_errors_or_returns_junk(monkeypatch):
    install_fake_genai(monkeypatch, error=RuntimeError("quota exceeded"))
    assert score_lead(LEAD, "rubric", "test-key") == heuristic_score(LEAD)

    install_fake_genai(monkeypatch, text="not json at all")
    assert score_lead(LEAD, "rubric", "test-key") == heuristic_score(LEAD)


def test_score_lead_without_a_key_never_calls_a_model(monkeypatch):
    models, _ = install_fake_genai(monkeypatch, text='{"score": 99, "reasoning": "no"}')
    assert score_lead(LEAD, "rubric", "") == heuristic_score(LEAD)
    assert models.calls == []


def test_score_visual_returns_a_bounded_integer(monkeypatch):
    monkeypatch.setattr(visual, "_load_images", lambda urls, limit, timeout: [object()])
    install_fake_genai(monkeypatch, text="7")
    assert visual.score_visual(["https://img.example/a.jpg"], "rubric", "test-key") == 7

    install_fake_genai(monkeypatch, text="11")
    assert visual.score_visual(["https://img.example/a.jpg"], "rubric", "test-key") is None

    install_fake_genai(monkeypatch, text="no number here")
    assert visual.score_visual(["https://img.example/a.jpg"], "rubric", "test-key") is None


def test_score_visual_skips_the_work_without_a_key_or_photos(monkeypatch):
    def explode(*_args, **_kwargs):
        raise AssertionError("images should not be downloaded without a key")

    monkeypatch.setattr(visual, "_load_images", explode)
    assert visual.score_visual(["https://img.example/a.jpg"], "rubric", "") is None
    assert visual.score_visual([], "rubric", "test-key") is None


def test_extract_businesses_turns_a_model_array_into_lead_records(monkeypatch):
    models, captured = install_fake_genai(
        monkeypatch,
        text=(
            '[{"Name": "Harbour Studio", "Phone": "555 0100", "Website": '
            '"https://harbour.example", "Address": "1 Dock St"},'
            ' {"Name": "", "Phone": "555 0199"}]'
        ),
    )
    page = (
        "<html><body><p>Harbour Studio is a bespoke furniture maker on Dock Street, "
        "open since 2014 and taking commissions across the harbour district.</p>"
        "</body></html>"
    )

    records = extract_businesses(
        page, "furniture makers", "https://list.example/austin", "test-key"
    )

    assert records == [
        {
            "Name": "Harbour Studio",
            "Type": "furniture makers",
            "Phone": "555 0100",
            "Website": "https://harbour.example",
            "Address": "1 Dock St",
            "Photo_URLs": [],
            "Source": "Web (https://list.example/austin)",
        }
    ]
    assert captured["api_key"] == "test-key"
    prompt = models.calls[0]["contents"]
    assert "furniture makers" in prompt
    assert "Harbour Studio is a bespoke furniture maker on Dock Street" in prompt


def test_extract_businesses_without_a_key_returns_nothing(monkeypatch):
    models, _ = install_fake_genai(monkeypatch, text='[{"Name": "Should not happen"}]')
    page = "<html><body><p>A long enough page to pass the length guard.</p></body></html>"

    assert extract_businesses(page, "niche", "https://list.example", "") == []
    assert models.calls == []
