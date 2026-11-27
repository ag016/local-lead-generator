"""Lead scoring.

Two paths:

1. `heuristic_score` — deterministic, no API key, based on observable signals.
2. `score_lead` — asks Gemini to weigh the same signals with the niche rubric.
   Falls back to the heuristic score if the call fails.

The score is a prioritisation aid, not a verdict on the business.
"""

import json

from enrichment.scoring_prompt import build_prompt  # re-exported for tests


def heuristic_score(lead: dict) -> tuple[int, str]:
    score = 0
    reasons = []

    if lead.get("Website"):
        score += 15
        reasons.append("has a website")

    if lead.get("Instagram"):
        score += 10
        reasons.append("has Instagram")

    tech = str(lead.get("Ad Tech", "") or "")
    if "Meta" in tech or "Google" in tech:
        score += 25
        reasons.append("already runs ad tags")

    visual = lead.get("Visual Score")
    if isinstance(visual, int):
        score += visual * 5
        reasons.append(f"visual score {visual}/10")

    if lead.get("Owner"):
        score += 5
        reasons.append("owner identified")

    score = max(0, min(100, score))
    reason = ", ".join(reasons) if reasons else "little public signal found"
    return score, reason


def score_lead(
    lead: dict,
    rubric: str,
    api_key: str,
    model: str = "gemini-2.5-flash",
) -> tuple[int, str]:
    if not api_key:
        return heuristic_score(lead)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=build_prompt(lead, rubric),
        )
        text = (response.text or "").strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.startswith("json"):
                text = text[4:]
        payload = json.loads(text)
        score = int(payload.get("score"))
        reason = str(payload.get("reasoning", "")).strip()
        return max(0, min(100, score)), reason or "no reasoning returned"
    except Exception as exc:  # noqa: BLE001 - scoring is best-effort
        print(f"[score] falling back to heuristic: {exc}")
        return heuristic_score(lead)
