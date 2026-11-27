# Local Lead Generator

**Find local businesses, enrich them, rank them, and keep a lightweight CRM.**
A Streamlit app that turns "who should I contact in this city this week?" into a
filtered, scored list with a WhatsApp link on every row.

Built and maintained by [Bifro Tech Inc.](https://bifro.ca)

---

## What it does

- **Two sources.** Google Maps places (via Serper) for local discovery, or web
  search for "best X in Y" listicles and award pages.
- **One fetch per website.** Owner name, Instagram handle, email addresses and
  premium-language signals come out of a single page load.
- **Ad-tech detection.** Flags sites already running a Meta Pixel or Google tag —
  the clearest public sign that a business spends on acquisition.
- **Optional photo scoring.** Gemini looks at listing photos and rates how
  premium the business presents, 1 to 10.
- **Two scoring paths.** With a Gemini key, leads are scored with the niche
  rubric. Without one, a deterministic score ranks them from observable signals,
  so the app is useful with zero AI spend.
- **Niche presets.** Search terms, scoring rubric, premium keywords and blocked
  domains for each niche. Adding one is a single dict.
- **A CRM that fits in a sheet.** Editable table, statuses, notes, CSV export,
  and optional two-way sync to Google Sheets through an Apps Script endpoint.
- **WhatsApp outreach links.** A `wa.me` link with your own message template
  pre-filled. Nothing is sent automatically.

## Quick start

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

You need a **Serper API key** for search. A Gemini key is optional but unlocks
photo scoring and the web-search source. Full walk-through:
[docs/SETUP.md](docs/SETUP.md).

## How it works

```
niche preset ─► search (Maps or web) ─► candidates
                                          │
                          fetch site once ─┴─► owner, Instagram, email,
                                               premium language, ad tags
                                          │
                          optional photo score (Gemini)
                                          │
                          score (AI or deterministic)
                                          │
                              table + CRM + WhatsApp links
```

## Configuration

`.env` holds the keys and the outreach template. The niche-specific parts live in
[`config/niches.py`](config/niches.py):

| Field | Used for |
| --- | --- |
| `search_terms` | What to search for |
| `visual_rubric` | How the model should judge photos |
| `premium_keywords` | Signals of a business that invests in itself |
| `blocked_domains` | Directories and marketplaces to ignore |

Phone numbers are normalised with `DEFAULT_COUNTRY_CODE`, then turned into a
`wa.me` link.

## Theme and palette

The app ships in a lilac-and-indigo palette — `#f1eef8` paper, `#1a1338` ink,
`#5b21b6` accent — but the look is fully editable. Two files hold the theme, and
they are meant to be changed together:

| File | What it owns |
| --- | --- |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Streamlit's own theme: paper and ink, widget backgrounds, border colour, radius, the data-grid header and the body/heading font stacks |
| [`utils/theme.py`](utils/theme.py) | The CSS Streamlit cannot express: numbered sidebar sections, editorial rules, hard button shadows and the dot grid |

| Token | Default | What it controls |
| --- | --- | --- |
| `--paper` | `#f1eef8` | main background and dot grid |
| `--ink` | `#1a1338` | headings, body text and the sidebar |
| `--accent` | `#5b21b6` | primary button shadow, focus and highlights |
| `--rule` | `#ddd6ec` | hairlines, tabs and borders |
| heading font | Hoefler Text stack | display headings |
| body font | system sans stack | body text and controls |

Change the colours in both files, or replace the font stacks with any installed
or self-hosted family. `streamlit run app.py` picks up `config.toml` on restart;
no build step is involved. Page title and product name live in `app.py`
(`st.set_page_config` and `st.title`), and the palette never touches the scoring
or Gemini code.

The masthead and footer are part of the same presentation layer: replace
`assets/bifro-logo-light.png` for the wordmark, and edit the copy and links in
`render_header()` / `render_footer()` in `utils/theme.py`. The footer links to
bifro.ca and the GitHub repository, so update both if you fork.

Everything visual — palette, typography, spacing, radii and shadows — is
customizable; every colour, typeface and radius is a token or a one-line CSS
rule, and nothing about the design is locked.

## Using it responsibly

This is a prospecting tool, and prospecting has rules.

- The search provider's terms govern the results. Read them.
- Serper and Gemini usage is also governed by their own terms and data policies.
  Do not send personal or confidential material you are not allowed to process.
- Cold outreach is regulated: CASL in Canada, GDPR/PECR in the EU and UK, TCPA
  in the US, and equivalents elsewhere. Identify yourself, say why you are
  writing, and offer a real opt-out.
- Honour opt-outs immediately and keep a suppression list.
- Small and relevant beats large and automated. Every time.

The app sends nothing on its own. It prepares a draft; you decide.

## Limits

- Google Maps results come from Serper, not Google directly. The free tier runs
  out quickly on large areas.
- Web search extraction needs Gemini; without it that source is disabled.
- Owner and email detection is heuristic. Verify before you rely on it.
- No scheduling, sequences, or bulk sending — deliberately.

## Need this adapted to your business?

This project is MIT licensed and free to use, including commercially.

Bifro Tech Inc. builds and operates tools like this for businesses: custom
niches, CRM integrations, enrichment pipelines, dashboards, and the boring
production parts that make them dependable. If you want this pointed at your
market, connected to your CRM, or turned into an internal tool your team
actually uses, that is the work we do.

- **Email:** info@bifro.ca
- **Website:** [bifro.ca](https://bifro.ca)

## Contributing

Issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md);
commits need a DCO sign-off.

## Licence

MIT © [Bifro Tech Inc.](https://bifro.ca). See [LICENSE](LICENSE) and
[NOTICE.md](NOTICE.md). The Bifro name and logo are trademarks and are not
licensed by MIT.
