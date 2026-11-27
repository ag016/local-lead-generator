"""Prompt construction for lead scoring, kept pure for testing."""

import json

OUTPUT_CONTRACT = """Return only a JSON object, with no markdown fences and no commentary:
{"score": <integer 1-100>, "reasoning": "<one sentence>"}"""


def build_prompt(lead: dict, rubric: str) -> str:
    signals = {
        "name": lead.get("Name", ""),
        "type": lead.get("Type", ""),
        "website": lead.get("Website", ""),
        "instagram": lead.get("Instagram", ""),
        "owner": lead.get("Owner", ""),
        "ad_tech": lead.get("Ad Tech", ""),
        "visual_score": lead.get("Visual Score", ""),
        "source": lead.get("Source", ""),
    }

    return (
        "You are prioritising local business leads for a small consultancy. "
        "Score how worth contacting this business is, from 1 to 100, using the "
        "evidence below. Be conservative: a high score needs observable signals "
        "that they invest in their business, not just a nice website.\n\n"
        f"Scoring guidance: {rubric}\n\n"
        f"Lead data:\n{json.dumps(signals, indent=2)}\n\n"
        f"{OUTPUT_CONTRACT}"
    )
