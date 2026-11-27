"""Visual quality scoring with Gemini.

Optional. When no API key is configured the caller skips this step and the
heuristic scorer takes over.
"""

import re
from io import BytesIO

import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}


def _load_images(urls: list[str], limit: int, timeout: int):
    """Download and downscale up to `limit` images. Failures are skipped."""
    from PIL import Image

    images = []
    for url in urls[:limit]:
        try:
            response = requests.get(url, headers=HEADERS, timeout=timeout)
            response.raise_for_status()
            image = Image.open(BytesIO(response.content)).convert("RGB")
            image.thumbnail((800, 800))
            images.append(image)
        except Exception:  # noqa: BLE001 - a bad image must not stop the batch
            continue
    return images


def score_visual(
    image_urls: list[str],
    rubric: str,
    api_key: str,
    model: str = "gemini-2.5-flash",
    max_images: int = 3,
    timeout: int = 10,
) -> int | None:
    """Return an integer from 1 to 10, or None when it cannot be scored."""
    if not image_urls or not api_key:
        return None

    images = _load_images(image_urls, max_images, timeout)
    if not images:
        return None

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            f"{rubric}\n\n"
            "Return only a single integer from 1 to 10. No words, no punctuation."
        )
        response = client.models.generate_content(
            model=model,
            contents=[prompt, *images],
        )
        match = re.search(r"\d+", response.text or "")
        if not match:
            return None
        score = int(match.group(0))
        return score if 1 <= score <= 10 else None
    except Exception as exc:  # noqa: BLE001 - report and continue
        print(f"[visual] scoring failed: {exc}")
        return None
