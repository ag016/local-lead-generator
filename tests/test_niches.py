from config.niches import get_niche, list_niches

REQUIRED_KEYS = {
    "id",
    "label",
    "emoji",
    "search_terms",
    "visual_rubric",
    "premium_keywords",
    "blocked_domains",
}


def test_every_niche_has_the_expected_shape():
    for niche in list_niches():
        assert REQUIRED_KEYS.issubset(niche.keys()), niche.get("id")
        assert niche["search_terms"], niche["id"]
        assert niche["visual_rubric"].strip(), niche["id"]


def test_ids_are_unique():
    ids = [niche["id"] for niche in list_niches()]
    assert len(ids) == len(set(ids))


def test_unknown_niche_falls_back_to_generic():
    assert get_niche("does-not-exist")["id"] == "generic"
    assert get_niche(None)["id"] == "generic"
