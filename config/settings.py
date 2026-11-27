"""Runtime settings.

Values come from the environment (or a local .env file). Nothing is hardcoded;
the app runs in a reduced mode when an optional key is missing.
"""

import os
from dataclasses import dataclass

try:  # python-dotenv is optional for tests and library use
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


DEFAULT_OUTREACH_MESSAGE = (
    "Hi {owner}, I came across {business} while looking at {niche} businesses "
    "in {location}. Is this the right place to ask about {topic}? "
    "If not, no problem at all."
)


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


@dataclass(frozen=True)
class Settings:
    serper_api_key: str
    gemini_api_key: str
    sheets_webapp_url: str
    default_country_code: str
    outreach_sender_name: str
    outreach_message: str
    outreach_topic: str
    gemini_model: str
    request_timeout: int
    max_article_chars: int

    @property
    def ai_enabled(self) -> bool:
        return bool(self.gemini_api_key)

    @property
    def search_enabled(self) -> bool:
        return bool(self.serper_api_key)

    @property
    def sheets_enabled(self) -> bool:
        return bool(self.sheets_webapp_url)


def get_settings(overrides: dict | None = None) -> Settings:
    """Build settings from env, applying explicit overrides last.

    Overrides exist so the dashboard can accept a key the user pastes in the
    sidebar without writing it to disk.
    """
    overrides = overrides or {}

    def pick(name: str, env_name: str, default: str = "") -> str:
        if overrides.get(name):
            return str(overrides[name]).strip()
        return _env(env_name, default)

    return Settings(
        serper_api_key=pick("serper_api_key", "SERPER_API_KEY"),
        gemini_api_key=pick("gemini_api_key", "GEMINI_API_KEY"),
        sheets_webapp_url=pick("sheets_webapp_url", "GOOGLE_SHEETS_WEBAPP_URL"),
        default_country_code=pick("default_country_code", "DEFAULT_COUNTRY_CODE", "1"),
        outreach_sender_name=pick("outreach_sender_name", "OUTREACH_SENDER_NAME"),
        outreach_message=pick(
            "outreach_message", "OUTREACH_MESSAGE", DEFAULT_OUTREACH_MESSAGE
        ),
        outreach_topic=pick("outreach_topic", "OUTREACH_TOPIC", "working together"),
        gemini_model=pick("gemini_model", "GEMINI_MODEL", "gemini-2.5-flash"),
        request_timeout=int(pick("request_timeout", "REQUEST_TIMEOUT", "15")),
        max_article_chars=int(pick("max_article_chars", "MAX_ARTICLE_CHARS", "80000")),
    )
