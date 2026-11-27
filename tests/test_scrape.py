from utils.scrape import (
    ad_library_url,
    detect_premium,
    extract_emails,
    extract_instagram,
    extract_owner,
    page_text,
)

HTML = """
<html>
  <body>
    <a href="https://instagram.com/northside.studio/">Instagram</a>
    <a href="mailto:hello@northside.example">Email</a>
    <p>Founded by Sam Rivera. Call 415 555 0123 or email hello@northside.example</p>
    <p>Our luxury, bespoke studio uses designer finishes.</p>
  </body>
</html>
"""


def test_page_text_drops_scripts_and_markup():
    text = page_text("<html><script>x()</script><p>Hello   world</p></html>")
    assert text == "Hello world"


def test_extracts_instagram_handle():
    assert extract_instagram(HTML) == "@northside.studio"


def test_ignores_instagram_post_links():
    html = '<a href="https://instagram.com/p/abc123">post</a>'
    assert extract_instagram(html) is None


def test_extracts_emails_from_text_and_mailto():
    emails = extract_emails(HTML)
    assert emails == ["hello@northside.example"]


def test_extracts_titled_owner():
    assert extract_owner("Founded by Sam Rivera") == "Sam Rivera"


def test_extracts_doctor_name():
    assert extract_owner("You will meet Dr. Ada Lovelace today") == "Dr. Ada Lovelace"


def test_owner_is_none_when_absent():
    assert extract_owner("We sell furniture.") is None


def test_detect_premium_uses_keyword_density():
    keywords = ["luxury", "bespoke", "designer"]
    assert detect_premium("luxury bespoke studio", keywords) == "Premium"
    assert detect_premium("a bespoke studio", keywords) == "Emerging"
    assert detect_premium("plain studio", keywords) == "Standard"
    assert detect_premium("", keywords) == "Unknown"


def test_ad_library_url_encodes_the_name():
    url = ad_library_url("Northside Studio")
    assert "Northside%20Studio" in url
    assert ad_library_url("") == ""
