"""Niche presets.

A preset tells the app what to search for, how to judge visual quality, and which
words suggest a premium business. Add your own with a new dict in `NICHES`.
"""


NICHES = {
    "aesthetic_clinic": {
        "id": "aesthetic_clinic",
        "label": "Aesthetic & cosmetic clinic",
        "emoji": "✨",
        "search_terms": [
            "Dermatologist",
            "Med Spa",
            "Cosmetic Clinic",
            "Skin Clinic",
            "Aesthetic Clinic",
        ],
        "visual_rubric": (
            "Rate how upscale and well-presented this business looks, from 1 to 10. "
            "A 1 is basic, worn, or messy. A 10 is a high-end, design-led "
            "establishment. Weigh lighting, materials, furniture, cleanliness and "
            "overall finish."
        ),
        "premium_keywords": [
            "luxury", "boutique", "concierge", "vip", "exclusive",
            "premium", "state-of-the-art", "aesthetic", "designer",
        ],
        "blocked_domains": [
            "justdial.com", "practo.com", "lybrate.com", "apollo247.com",
            "sulekha.com", "indiamart.com", "myupchar.com", "clinicspots.com",
        ],
    },
    "dental": {
        "id": "dental",
        "label": "Dental practice",
        "emoji": "🦷",
        "search_terms": ["Dentist", "Dental Clinic", "Orthodontist", "Implant Clinic"],
        "visual_rubric": (
            "Rate how modern and well-presented this dental practice looks, from 1 "
            "to 10. Consider equipment, treatment rooms, lighting, cleanliness and "
            "waiting area."
        ),
        "premium_keywords": [
            "luxury", "premium", "invisalign", "implants", "smile makeover",
            "state-of-the-art", "boutique",
        ],
        "blocked_domains": [
            "justdial.com", "practo.com", "lybrate.com", "sulekha.com",
            "indiamart.com", "clinicspots.com",
        ],
    },
    "furniture": {
        "id": "furniture",
        "label": "Furniture & interiors",
        "emoji": "🛋️",
        "search_terms": [
            "Furniture Store",
            "Sofa Store",
            "Interior Designer",
            "Furniture Manufacturer",
        ],
        "visual_rubric": (
            "Rate the visual quality of this furniture or interiors business from 1 "
            "to 10. Consider product photography, showroom presentation, material "
            "quality and brand consistency."
        ),
        "premium_keywords": [
            "bespoke", "handcrafted", "italian leather", "solid wood", "designer",
            "premium", "luxury", "heirloom", "made to order",
        ],
        "blocked_domains": [
            "indiamart.com", "amazon.com", "flipkart.com", "wayfair.com",
            "ikea.com", "pepperfry.com", "urbanladder.com",
        ],
    },
    "home_services": {
        "id": "home_services",
        "label": "Home services",
        "emoji": "🏠",
        "search_terms": [
            "Home Staging",
            "Interior Stylist",
            "Renovation Contractor",
            "Home Organiser",
        ],
        "visual_rubric": (
            "Rate the portfolio quality of this home services business from 1 to 10. "
            "Consider photography, finish, staging and consistency of the work shown."
        ),
        "premium_keywords": [
            "bespoke", "luxury", "premium", "design-led", "portfolio",
            "award-winning", "editorial",
        ],
        "blocked_domains": ["homestars.com", "houzz.com", "thumbtack.com"],
    },
    "fitness": {
        "id": "fitness",
        "label": "Fitness & studio",
        "emoji": "🏋️",
        "search_terms": [
            "Personal Trainer",
            "Gym",
            "Pilates Studio",
            "Yoga Studio",
            "Boutique Fitness",
        ],
        "visual_rubric": (
            "Rate how premium this fitness business looks from 1 to 10. Consider "
            "equipment, space, lighting, branding and the quality of the photos."
        ),
        "premium_keywords": [
            "boutique", "premium", "luxury", "private", "membership",
            "performance", "reformer", "studio",
        ],
        "blocked_domains": ["classpass.com", "mindbodyonline.com", "yell.com"],
    },
    "professional_services": {
        "id": "professional_services",
        "label": "Professional services",
        "emoji": "💼",
        "search_terms": [
            "Accounting Firm",
            "Law Firm",
            "Consultancy",
            "Financial Advisor",
            "Architecture Studio",
        ],
        "visual_rubric": (
            "Rate the credibility and presentation of this professional services "
            "firm from 1 to 10. Consider website quality, team page, case studies "
            "and clarity of positioning."
        ),
        "premium_keywords": [
            "advisory", "boutique", "partner-led", "specialist", "award-winning",
            "chartered", "accredited",
        ],
        "blocked_domains": ["yelp.com", "yellowpages.ca", "bbb.org"],
    },
    "generic": {
        "id": "generic",
        "label": "Generic local business",
        "emoji": "🏪",
        "search_terms": ["Business", "Store", "Service"],
        "visual_rubric": (
            "Rate how professional and well-presented this business looks from 1 to "
            "10. Consider photography, design, clarity and overall quality."
        ),
        "premium_keywords": ["premium", "luxury", "boutique", "award-winning", "design-led"],
        "blocked_domains": ["yelp.com", "yellowpages.ca", "bbb.org"],
    },
}


def get_niche(niche_id: str | None) -> dict:
    return NICHES.get(niche_id or "", NICHES["generic"])


def list_niches() -> list[dict]:
    return list(NICHES.values())
