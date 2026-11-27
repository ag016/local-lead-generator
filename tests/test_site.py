from utils.site import enrich_from_html

HTML = """
<html><body>
  <a href="https://instagram.com/harbour.studio">Instagram</a>
  <a href="mailto:hi@harbour.example">Email us</a>
  <a href="/about">About us</a>
  <p>Founder: Alex Chen</p>
  <p>Bespoke, luxury furniture for design-led homes.</p>
</body></html>
"""


def test_extracts_all_signals_from_one_page():
    result = enrich_from_html(HTML, ["luxury", "bespoke", "designer"], "https://harbour.example")

    assert result["Owner"] == "Alex Chen"
    assert result["Instagram"] == "@harbour.studio"
    assert result["Emails"] == ["hi@harbour.example"]
    assert result["Premium"] == "Premium"


def test_empty_html_returns_safe_defaults():
    result = enrich_from_html("", ["luxury"])
    assert result == {"Owner": "", "Instagram": "", "Emails": [], "Premium": "Unknown"}
