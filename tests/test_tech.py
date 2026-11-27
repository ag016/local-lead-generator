from enrichment.tech import check_ad_tech, detect_ad_tech


def test_detects_meta_pixel():
    html = "<script src='https://connect.facebook.net/en_US/fbevents.js'></script>"
    result = detect_ad_tech(html)
    assert result["has_meta_pixel"] is True
    assert result["has_google_tag"] is False
    assert result["label"] == "Meta Pixel"


def test_detects_google_tag_manager():
    html = "<script>window.dataLayer=[];gtm-ABC123</script>"
    result = detect_ad_tech(html)
    assert result["has_google_tag"] is True
    assert result["has_meta_pixel"] is False


def test_detects_both():
    html = "fbq('init'); gtag('config')"
    result = detect_ad_tech(html)
    assert result["label"] == "Meta Pixel + Google tag"


def test_no_tags():
    assert detect_ad_tech("<html><body>Hello</body></html>")["label"] == "None"


def test_missing_url_does_not_hit_the_network():
    assert check_ad_tech("")["label"] == "No website"
    assert check_ad_tech(None)["label"] == "No website"
