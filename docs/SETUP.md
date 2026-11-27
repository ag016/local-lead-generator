# Setup

About 20 minutes, most of it creating API keys.

## 1. Install

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

The app opens at `http://localhost:8501`.

Python 3.10+ is required. Everything runs locally — there is no server, no
database, and no account.

## 2. Search key (required)

The Google Maps source uses [Serper](https://serper.dev), which wraps Google
Places behind a simple API.

1. Sign up at serper.dev.
2. Copy the API key from the dashboard.
3. Put it in `.env` as `SERPER_API_KEY`.

Why a paid wrapper rather than scraping Google Maps directly: the direct
approach breaks frequently, requires a headless browser, and violates Google's
terms. Serper has a free trial credit, and the per-search cost is small.

You can also paste a key into the sidebar at runtime; it is held in the session
and never written to disk.

## 3. Gemini key (optional)

Needed for photo scoring and for the "Web search" source, which uses a model to
turn article text into structured records.

1. Go to [aistudio.google.com](https://aistudio.google.com), create an API key.
2. Put it in `.env` as `GEMINI_API_KEY`.

Without it the app still works on the Google Maps source: visual scoring is
disabled and leads are ranked with the deterministic score.

## 4. Google Sheets CRM (optional)

1. Create a Google Sheet.
2. Open **Extensions → Apps Script**.
3. Replace the default code with the contents of
   [`scripts/apps_script.gs`](../scripts/apps_script.gs), then save.
4. **Deploy → New deployment → Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone** (the script is the only way in; treat the URL as
     a secret)
5. Copy the `/exec` URL into `.env` as `GOOGLE_SHEETS_WEBAPP_URL`.
6. In the app, use **CRM → reload** after edits made outside the app.

The script creates a `Leads` sheet on first write and upserts by phone number.

## 5. Run a search

1. Pick a niche.
2. Enter a location — a city name or a full address both work.
3. Choose search terms.
4. Leave the filters off for the first run; you want to see the raw yield.
5. Press **Run search**.

Enrichment fetches each business website once, then checks for ad tags, social
links, an owner name and premium language.

## 6. Tune the niche

Everything niche-specific lives in [`config/niches.py`](../config/niches.py):

- `search_terms` — the phrases sent to Maps or the search engine
- `visual_rubric` — what the model should weigh when scoring photos
- `premium_keywords` — words that suggest a business invests in itself
- `blocked_domains` — directories and marketplaces to skip

Copy an existing block, change the values, and it appears in the niche picker.

## 7. Outreach

The WhatsApp column builds a `wa.me` link with your message pre-filled. The
template lives in `.env`:

```
OUTREACH_MESSAGE=Hi {owner}, I came across {business} while looking at {niche} businesses in {location}. Is this the right place to ask about {topic}? If not, no problem at all.
```

Available placeholders: `{owner}`, `{business}`, `{niche}`, `{location}`,
`{topic}`, `{sender}`.

Nothing is sent automatically. The app opens a draft; you press send.

## Compliance

Scraping public pages and messaging businesses both have rules:

- **The search API's terms** govern what you may do with results. Read them.
- **Outreach law** applies to cold messages: CASL in Canada, GDPR/PECR in the
  EU and UK, TCPA in the US, and equivalents elsewhere. In most places a
  business-to-business cold message is allowed only with identification, a
  genuine opt-out, and no misleading claims.
- **Keep it small and relevant.** A hundred well-researched messages beat ten
  thousand automated ones, and they are less likely to get your number blocked.
- **Honour opt-outs immediately** and keep a suppression list.

This tool helps you find and organise businesses. What you do next is your
responsibility, and the README says so plainly.
