# AGENTS.md

Read this before changing anything. It explains the shape of the project, the
rules that must not break, and how to prove a change works.

## What this is

A local Streamlit application that finds local businesses from search results,
enriches them from their own websites, ranks them, and keeps a simple CRM. It has
no server, no database, and no user accounts. State lives in Streamlit's session
and, optionally, in a Google Sheet.

## Stack

- Python **3.10+** (CI runs 3.12)
- Streamlit for the UI, pandas for the tables
- Serper for place and web search
- Google Gemini (`google-genai`) for photo scoring, article extraction and lead
  scoring — all optional except article extraction
- `requests` + BeautifulSoup for site parsing, `cloudscraper` for article fetches
- pytest + ruff

## Commands

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

streamlit run app.py     # app on :8501
pytest                   # test suite
ruff check .             # lint
ruff check --fix .       # apply safe fixes
```

## Repository map

| Path | Responsibility |
| --- | --- |
| `app.py` | Streamlit UI, the enrichment pipeline, session state. Keep orchestration here. |
| `config/settings.py` | Env parsing, defaults, optional overrides from the sidebar. |
| `config/niches.py` | Niche presets: search terms, rubric, keywords, blocked domains. |
| `scrapers/maps.py` | Serper Places search and radius filtering. |
| `scrapers/web_search.py` | Search, article fetch, Gemini extraction. |
| `enrichment/tech.py` | Ad-tag detection (`detect_ad_tech` is pure). |
| `enrichment/visual.py` | Gemini vision scoring. |
| `enrichment/scoring.py` | `heuristic_score` and `score_lead`. |
| `enrichment/scoring_prompt.py` | Pure prompt builder. |
| `utils/site.py` | One fetch per site, then all parsing. |
| `utils/scrape.py` | Pure parsing: owner, Instagram, email, premium language. |
| `utils/phone.py` | Phone normalisation for `wa.me` links. |
| `utils/outreach.py` | Message template and link building. |
| `utils/sheets.py` | Apps Script bridge. |
| `utils/theme.py` | Presentation-only Streamlit CSS, masthead and footer; palette and type tokens. |
| `.streamlit/config.toml` | Streamlit theme: surfaces, borders, radius, fonts, data grid. |
| `assets/bifro-logo-light.png` | Masthead wordmark. Replace it (or remove it) to rebrand. |
| `scripts/apps_script.gs` | The Google-side web app. |
| `tests/` | Behavioural tests. No network. |

## Environment

See `.env.example`. Nothing is required for the app to start; features degrade.

| Variable | Effect when missing |
| --- | --- |
| `SERPER_API_KEY` | Search is disabled; a warning is shown |
| `GEMINI_API_KEY` | No photo scoring, no web search, deterministic score only |
| `GOOGLE_SHEETS_WEBAPP_URL` | CRM stays in the session only |
| `DEFAULT_COUNTRY_CODE` | Defaults to `1` |
| `OUTREACH_MESSAGE` | A neutral default template is used |
| `OUTREACH_TOPIC` | Defaults to "working together" |

## Invariants

1. **No hardcoded credentials, ever.** Keys come from the environment or from the
   session-only sidebar override. Do not add defaults, bypass codes, or fallback
   keys.
2. **The app must work without Gemini.** Any new AI feature needs a deterministic
   path or a clear disabled state. The three Gemini integrations are protected by
   `tests/test_ai.py` and the AI check in `../scripts/audit.sh`; never delete a
   model call or its fallback just to make a check pass.
3. **No network calls in tests.** Parsing functions take strings, not URLs, for
   exactly this reason. Keep that split.
4. **Normalise phone numbers through `utils/phone.py`.** `wa.me` links break on
   punctuation and missing country codes.
5. **Escape nothing into the sheet as a non-string.** `build_payload` stringifies
   and converts NaN to an empty string; the Apps Script parses JSON strictly.
6. **Niche behaviour belongs in `config/niches.py`.** No clinic-, furniture- or
   city-specific logic in the pipeline.
7. **Outreach is a draft link.** Never add automatic sending, bulk messaging, or
   scraping of private data.
8. **Keep the compliance language.** `README.md` and `docs/SETUP.md` explain the
   legal constraints; do not quietly remove that section.

## Design tokens

The Streamlit shell is themed in two presentation-only files:

- `.streamlit/config.toml` — Streamlit's native theme: paper and ink, widget
  surfaces, border colour, radius, data-grid header and the font stacks. Read at
  startup.
- `utils/theme.py` — the CSS Streamlit cannot express: numbered sidebar sections,
  editorial rules, hard shadows and the dot grid. The same palette is declared at
  the top of `_CSS`.

Rules:

- Keep the palette in both files in sync; change them together.
- Use the CSS variables in any new markup. Do not hardcode hex values.
- `utils/theme.py` is presentation-only. Never import scoring, scraping, Gemini or
  settings into it, and never let a theme change alter a model call. Its
  `render_header()`/`render_footer()` chrome must not read app state.
- The palette and font stacks are documented customization points (README →
  Theme and palette), so keep the token names stable.
- Fonts are system stacks with no network fetch. If you add a web font, document
  the external dependency and keep a local fallback.

## Common tasks

**Add a niche.** Append a dict to `NICHES` with `id`, `label`, `emoji`,
`search_terms`, `visual_rubric`, `premium_keywords`, `blocked_domains`. It shows
up in the picker; `tests/test_niches.py` validates shape.

**Change the score.** Edit `heuristic_score` for the no-AI path and
`scoring_prompt.build_prompt` for the AI path. Both return `(score, reason)`.

**Add an enrichment field.** Fetch it in `utils/site.enrich_from_html`, surface it
in `app.py`, and add a test using the inline HTML fixture pattern in
`tests/test_site.py`.

**Change the sheet schema.** The Apps Script adds unknown columns automatically.
No migration needed; just send the new key from `app.py`.

**Swap the search provider.** `scrapers/maps.py` and `scrapers/web_search.py` are
the only files that know about Serper. Return the same dict shape:
`Name`, `Type`, `Phone`, `Website`, `Address`, `Photo_URLs`, `Source`.

**Retheme the app.** Edit the palette in both `.streamlit/config.toml` and
`utils/theme.py`, restart Streamlit, and check the sidebar, tabs and data grid.
The README documents every token; no scoring or Gemini code should change.

## Testing

```bash
pytest -q
ruff check .
```

The suite covers phone normalisation, outreach links, niche completeness, ad-tag
detection, HTML parsing, site enrichment, heuristic scoring, prompt construction,
sheet payloads and every Gemini call/fallback (`tests/test_ai.py` stubs
`google.genai`, so no key or network is needed). Anything touching those needs a
test. `streamlit.testing.v1.AppTest` can boot the UI headlessly when you need to
assert a control still exists; visual changes still want a click-through.

## Gotchas

- `streamlit run` executes the whole file on every interaction. Keep expensive
  work behind buttons, and use `st.session_state` for results.
- `st.data_editor` returns edits in `session_state[key]["edited_rows"]`; indices
  refer to the displayed frame. Guard against rows added in the same edit.
- The Apps Script returns `{ok, rows}` on GET. `utils.sheets.fetch_leads` accepts
  a bare list too, so old deployments keep working.
- `google-genai` is imported lazily inside functions. Do not move it to module
  scope: tests and the no-AI path must not require it.
- The app never writes `.env`. If you add a settings field, update
  `.env.example` and `config/settings.py` together.
- `.streamlit/config.toml` is read when the server starts; restart `streamlit
  run` after theme edits. `utils/theme.py` is imported once and cached, so a CSS
  change there also needs a restart — a browser refresh is not enough.

## Where to get help

Bifro Tech Inc. built this and adapts it for businesses: info@bifro.ca ·
[bifro.ca](https://bifro.ca)
