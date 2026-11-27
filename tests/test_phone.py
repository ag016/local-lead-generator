from utils.phone import digits_only, normalise_phone


def test_strips_formatting():
    assert digits_only("(415) 555-0123") == "4155550123"
    assert digits_only("no digits") == ""


def test_prepends_country_code_for_local_numbers():
    assert normalise_phone("9876543210", "91") == "919876543210"
    assert normalise_phone("(415) 555-0123", "1") == "14155550123"


def test_keeps_numbers_that_already_have_the_country_code():
    assert normalise_phone("+1 415 555 0123", "1") == "14155550123"
    assert normalise_phone("0044 20 7946 0958", "44") == "442079460958"


def test_drops_a_local_trunk_prefix():
    assert normalise_phone("09876543210", "91") == "919876543210"


def test_returns_empty_for_unusable_input():
    assert normalise_phone("", "1") == ""
    assert normalise_phone(None, "1") == ""
