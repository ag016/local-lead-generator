from urllib.parse import unquote

from utils.outreach import (
    build_message,
    build_outreach_link,
    build_whatsapp_link,
    first_name,
)

TEMPLATE = "Hi {owner}, I saw {business} in {location}. About {topic}?"


def test_first_name_handles_titles_and_junk():
    assert first_name("Dr. Ada Lovelace") == "Ada"
    assert first_name("Sam Rivera") == "Sam"
    assert first_name("Not Found") == ""
    assert first_name("") == ""
    assert first_name(None) == ""


def test_build_message_fills_placeholders():
    message = build_message(
        TEMPLATE,
        owner="Dr. Ada Lovelace",
        business="Northside Clinic",
        location="Austin",
        topic="new patient enquiries",
    )
    assert message == "Hi Ada, I saw Northside Clinic in Austin. About new patient enquiries?"


def test_missing_owner_falls_back_to_a_neutral_greeting():
    message = build_message(TEMPLATE, business="Northside Clinic", location="Austin", topic="ads")
    assert message.startswith("Hi there,")


def test_malformed_template_does_not_raise():
    message = build_message("Hi {unknown_placeholder}", business="Northside Clinic")
    assert "Northside Clinic" in message


def test_whatsapp_link_normalises_and_encodes():
    link = build_whatsapp_link("(415) 555-0123", "Hello there", "1")
    assert link.startswith("https://wa.me/14155550123?text=")
    assert unquote(link.split("text=")[1]) == "Hello there"


def test_whatsapp_link_is_empty_without_a_number():
    assert build_whatsapp_link("", "Hello", "1") == ""


def test_build_outreach_link_combines_both_steps():
    link = build_outreach_link(
        "(415) 555-0123",
        "Sam Rivera",
        "Northside Clinic",
        TEMPLATE,
        location="Austin",
        topic="ads",
        default_country_code="1",
    )
    assert "14155550123" in link
    assert "Northside%20Clinic" in link
