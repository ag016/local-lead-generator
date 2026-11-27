"""Paper-and-ink theme for the Streamlit shell.

Presentation only. This module must not import or call anything that scores,
scrapes or fetches: it exists so the UI matches the rest of the Bifro tools
without moving a single line of the Gemini pipeline.

Keep the palette in sync with `.streamlit/config.toml`; that file covers the
widgets Streamlit renders outside the DOM (select menus, the data grid), this
file covers the details it cannot express.
"""

import base64
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import streamlit as st

_CSS = """
<style>
:root {
  --paper: #f1eef8;
  --paper-raised: #fbfaff;
  --ink: #1a1338;
  --ink-soft: #352c56;
  --muted: #5f5877;
  --rule: #ddd6ec;
  --accent: #5b21b6;
  --accent-soft: #e4dcf7;
  --sidebar-rule: #2f2552;
  --display: "Hoefler Text", Baskerville, Georgia, serif;
}

.stApp {
  background-color: var(--paper);
  background-image: radial-gradient(
    color-mix(in srgb, var(--ink) 4%, transparent) 1px,
    transparent 1px
  );
  background-size: 24px 24px;
}

[data-testid="stHeader"] {
  background: var(--paper);
  border-bottom: 1px solid var(--rule);
}

/* On a phone the sidebar is collapsed, so this control sits on the paper
   header. The sidebar text colour would make it invisible there. */
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
  color: var(--ink) !important;
}

[data-testid="stMainBlockContainer"],
.block-container {
  max-width: 1180px;
  /* The toolbar is fixed at 60px; clear it before the masthead starts. */
  padding-top: 4.35rem;
  padding-bottom: 4.5rem;
}

/* ---------------------------------------------------------------- type */

h1, h2, h3, h4 {
  color: var(--ink);
  letter-spacing: -0.02em;
}

[data-testid="stMainBlockContainer"] h1,
.block-container h1 {
  font-weight: 500;
  font-size: clamp(1.9rem, 6vw, 3.1rem);
  line-height: 1.1;
  padding-bottom: 0.55rem;
  border-bottom: 1px solid var(--rule);
}

[data-testid="stMarkdownContainer"] p {
  color: var(--ink);
}

[data-testid="stCaptionContainer"] p,
.stCaption p {
  color: var(--muted);
  line-height: 1.55;
}

a {
  text-underline-offset: 3px;
}

::selection {
  background: var(--accent-soft);
  color: var(--ink);
}

hr {
  border-color: var(--rule);
}

/* -------------------------------------------------------------- buttons */

.stButton button,
.stDownloadButton button,
[data-testid="stBaseButton-secondary"] {
  border-radius: 0;
  border: 1px solid var(--ink);
  background: var(--paper-raised);
  color: var(--ink);
  font-weight: 600;
  letter-spacing: 0.01em;
  transition: transform 0.12s ease, box-shadow 0.12s ease, background 0.12s ease;
}

.stButton button:hover,
.stDownloadButton button:hover,
[data-testid="stBaseButton-secondary"]:hover {
  background: #ffffff;
  border-color: var(--ink);
  color: var(--ink);
  transform: translate(-1px, -1px);
  box-shadow: 2px 2px 0 var(--ink);
}

.stButton button[kind="primary"],
[data-testid="stBaseButton-primary"] {
  background: var(--ink);
  color: var(--paper);
  border-color: var(--ink);
  box-shadow: 3px 3px 0 var(--accent);
}

.stButton button[kind="primary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
  background: var(--ink-soft);
  color: var(--paper);
  border-color: var(--ink);
  box-shadow: 4px 4px 0 var(--accent);
}

/* Streamlit gives the label paragraph its own text colour. Without this the
   primary button renders ink-on-ink and the label disappears. */
.stButton button p,
.stButton button span,
.stButton button div,
.stDownloadButton button p,
.stDownloadButton button span,
.stDownloadButton button div,
[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] span,
[data-testid="stBaseButton-secondary"] p,
[data-testid="stBaseButton-secondary"] span {
  color: inherit !important;
  -webkit-text-fill-color: inherit;
  opacity: 1;
}

/* Streamlit paints icon glyphs on the button colour, which goes invisible
   wherever a dark button sits on a dark sidebar. Keep glyphs on the same
   colour as the label. */
.stButton button [data-testid="stIconMaterial"],
.stDownloadButton button [data-testid="stIconMaterial"],
.stButton button svg,
.stDownloadButton button svg {
  color: inherit !important;
  fill: currentColor;
}

/* ------------------------------------------------- slider value + chips */

/* The thumb bubble is filled with the theme accent, but Streamlit keeps the
   value text at the sidebar's light body colour: white on pale violet. */
[data-testid="stSliderThumbValue"],
[data-testid="stSliderThumbValue"] p {
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

[data-testid="stSliderThumbValue"] {
  padding: 0 0.4rem;
  background: var(--accent-soft);
  border: 1px solid color-mix(in srgb, var(--ink) 22%, transparent);
  line-height: 1.4;
}

/* The floating value renders 30px above the track, inside the label band.
   Space the label away from the track so the two never collide. */
[data-testid="stSlider"] [data-testid="stWidgetLabel"] {
  margin-bottom: 1.15rem;
}

/* Ticks fade in on hover only. Phones never hover, so show the range always. */
[data-testid="stSliderTickBar"] {
  opacity: 1 !important;
}

[data-testid="stSliderTickBar"] p {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.66rem;
  letter-spacing: 0.02em;
  color: var(--muted);
}

[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {
  background: #c4b5fd;
  border-color: #c4b5fd;
}

[data-testid="stSidebar"] [data-testid="stSliderTickBar"] p {
  color: #b0a7c6;
}

/* Multiselect chips are accent-filled too; their label ships white, which is
   unreadable on pale violet. This hits both the BaseWeb and react-aria DOMs. */
[data-baseweb="tag"],
[data-baseweb="tag"] span,
[data-baseweb="tag"] p,
[data-baseweb="tag"] div,
[data-testid="stMultiSelectTagsContainer"],
[data-testid="stMultiSelectTagsContainer"] span,
[data-testid="stMultiSelectTagsContainer"] p,
[data-testid="stMultiSelectTagsContainer"] div {
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
  font-weight: 600;
}

[data-baseweb="tag"],
[data-testid="stMultiSelectTagsContainer"] > span {
  background-color: var(--accent-soft);
  border: 1px solid color-mix(in srgb, var(--ink) 20%, transparent);
  border-radius: 0;
  padding: 0.1rem 0.35rem;
}

[data-baseweb="tag"] svg,
[data-testid="stMultiSelectTagsContainer"] svg,
[data-testid="stMultiSelectTagsContainer"] [data-testid="stIconMaterial"] {
  color: var(--ink) !important;
  fill: currentColor;
}

/* --------------------------------------------------------------- inputs */

/* Streamlit 1.6x renders inputs through react-aria, not BaseWeb. Keep both
   selector families so the theme survives an upgrade in either direction. */
[data-baseweb="input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div,
[data-testid="stTextInputRootElement"],
[data-testid="stSelectbox"] .react-aria-ComboBox,
[data-testid="stMultiSelect"] .react-aria-ComboBox {
  border-radius: 0;
}

[data-testid="stMainBlockContainer"] [data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stMainBlockContainer"] [data-testid="stTextInputRootElement"]:has(input:focus),
[data-testid="stMainBlockContainer"] .react-aria-ComboBox:focus-within {
  box-shadow: inset 0 0 0 1px var(--ink);
  border-color: var(--ink);
}

/* The theme's global border colour is a light hairline meant for paper. On the
   dark sidebar it turns every field into a bright white box. */
[data-testid="stSidebar"] [data-testid="stTextInputRootElement"],
[data-testid="stSidebar"] .react-aria-ComboBox {
  border: 1px solid #3d3168;
  background-color: #221a44;
}

[data-testid="stSidebar"] [data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stSidebar"] .react-aria-ComboBox:focus-within {
  border-color: #c4b5fd;
  box-shadow: inset 0 0 0 1px #c4b5fd;
}

/* ------------------------------------------------------------ navigation */

[data-baseweb="tab-list"],
[data-testid="stTabs"] [role="tablist"] {
  gap: 2.2rem;
  border-bottom: 1px solid var(--rule);
}

[data-baseweb="tab"],
[data-testid="stTabs"] [role="tab"] {
  padding: 0.4rem 0 0.7rem;
  min-height: 46px;
  cursor: pointer;
}

[data-baseweb="tab"] p,
[data-testid="stTabs"] [role="tab"] p {
  font-family: var(--display);
  font-size: 1.08rem;
  letter-spacing: 0.01em;
  color: var(--muted);
}

[data-testid="stTabs"] [role="tab"]:hover p {
  color: var(--ink);
}

[data-baseweb="tab"][aria-selected="true"] p,
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {
  color: var(--ink);
  font-weight: 600;
}

[data-baseweb="tab-highlight"],
[data-testid="stTabs"] .react-aria-SelectionIndicator {
  height: 2px;
  border-radius: 0;
  background: var(--ink);
}

/* ---------------------------------------------------------------- panels */

[data-testid="stAlertContainer"] {
  border-radius: 0;
  border: 1px solid var(--rule);
  border-left: 3px solid var(--ink);
  background: var(--paper-raised);
  color: var(--ink);
  padding: 0.85rem 1rem;
}

[data-testid="stAlertContainer"] p {
  font-size: 0.95rem;
  line-height: 1.55;
}

[data-testid="stAlertContainer"] code {
  font-size: 0.86em;
  padding: 0.05rem 0.3rem;
  background: var(--accent-soft);
  border-radius: 0;
}

[data-testid="stAlertContainer"] p,
[data-testid="stAlertContainer"] code {
  color: var(--ink);
}

/* The accent rule carries the meaning now that the tinted fills are gone. */
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
  border-left-color: #b7791f;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
  border-left-color: #b3261e;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
  border-left-color: #2f6f4e;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
  border-left-color: var(--accent);
}

[data-testid="stExpander"] details {
  border-radius: 0;
  border: 1px solid var(--rule);
  background: transparent;
}

[data-testid="stExpander"] summary {
  font-family: Georgia, "Times New Roman", serif;
}

[data-testid="stProgress"] [role="progressbar"] > div {
  background-color: var(--ink) !important;
}

[data-testid="stDataFrame"],
[data-testid="stDataEditor"],
.stDataFrame {
  border: 1px solid var(--rule);
}

[data-testid="stToast"] {
  border-radius: 0;
  border: 1px solid var(--ink);
  box-shadow: 3px 3px 0 rgba(7, 23, 47, 0.16);
}

/* ------------------------------------------------------------- chrome */

.bifro-masthead {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.8rem 1.5rem;
  padding-bottom: 1rem;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid var(--rule);
}

.bifro-masthead .bifro-brand {
  display: inline-flex;
  align-items: center;
  gap: 0.8rem;
  /* Streamlit underlines every anchor inside stMarkdown with a more
     specific selector; the wordmark should read as a logo, not a link. */
  text-decoration: none !important;
}

.bifro-brand img {
  display: block;
  height: 26px;
  width: auto;
}

.bifro-brand span,
.bifro-wordmark {
  font-family: var(--display);
  font-size: 1rem;
  letter-spacing: 0.01em;
  color: var(--ink);
  text-decoration: none;
}

.bifro-brand:hover span {
  text-decoration: underline;
  text-underline-offset: 4px;
}

.bifro-wordmark {
  font-size: 1.35rem;
  font-weight: 600;
}

.bifro-tag {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.6rem;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--muted);
  border: 1px solid var(--rule);
  padding: 0.35rem 0.55rem;
}

.bifro-footer {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.5rem 1.5rem;
  margin-top: 3.5rem;
  padding-top: 1.2rem;
  border-top: 1px solid var(--rule);
  font-size: 0.76rem;
}

.bifro-footer p {
  margin: 0;
  color: var(--muted);
}

.bifro-footer a {
  color: var(--ink);
  text-underline-offset: 3px;
}

/* -------------------------------------------------------------- desktop */

@media (min-width: 701px) {
  /* The toolbar is empty on a wide screen except for the menu, so it does not
     need a band of its own; the masthead rule is the top edge. */
  [data-testid="stHeader"] {
    background: transparent;
    border-bottom: 0;
  }

  [data-testid="stMainBlockContainer"],
  .block-container {
    padding-top: 1.4rem;
  }

  /* A 1000px-wide primary button reads as a banner, not a button. */
  [data-testid="stBaseButton-primary"],
  .stButton button[kind="primary"] {
    max-width: 340px;
  }
}

/* --------------------------------------------------------------- phone */

@media (max-width: 700px) {
  .bifro-tag {
    display: none;
  }

  [data-testid="stMainBlockContainer"],
  .block-container {
    padding-left: 1.05rem;
    padding-right: 1.05rem;
    padding-top: 4.1rem;
    padding-bottom: 3rem;
  }

  .bifro-masthead {
    margin-bottom: 1.1rem;
    padding-bottom: 0.8rem;
  }

  .bifro-brand {
    gap: 0.6rem;
  }

  .bifro-brand img {
    height: 22px;
  }

  .bifro-brand span {
    font-size: 0.95rem;
  }

  .bifro-footer {
    margin-top: 2.5rem;
    font-size: 0.75rem;
  }

  /* 44px minimum tap targets, per platform guidance. */
  .stButton button,
  .stDownloadButton button {
    min-height: 46px;
    padding: 0.6rem 1rem;
    font-size: 1rem;
  }

  [data-baseweb="input"],
  [data-baseweb="textarea"],
  [data-baseweb="select"] > div {
    min-height: 44px;
  }

  [data-baseweb="tab"] p {
    font-size: 1rem;
  }

  /* The sidebar toggle needs a real hit area; the glyph alone is 28px. */
  [data-testid="stExpandSidebarButton"] {
    min-width: 44px;
    min-height: 44px;
    margin: 0.25rem 0.4rem;
    padding: 0.4rem;
  }

  [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
    color: var(--ink) !important;
    font-size: 1.25rem;
  }

  [data-testid="stSidebarCollapseButton"] button {
    min-width: 44px;
    min-height: 44px;
  }

  [data-testid="stSidebarUserContent"] {
    padding-left: 1rem;
    padding-right: 1rem;
    padding-bottom: 3rem;
  }

  [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    font-size: 0.95rem;
  }

  /* Sliders are hard to grab on touch; fatten the thumb only. */
  [data-testid="stSlider"] [role="slider"] {
    height: 24px;
    width: 24px;
  }
}

/* --------------------------------------------------------------- sidebar */

[data-testid="stSidebar"] {
  counter-reset: section;
}

/* Each heading is its own markdown block, so `:first-of-type` would match all
   of them; every section carries the rule. */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
  counter-increment: section;
  margin-top: 1.4rem;
  padding-top: 1.4rem;
  border-top: 1px solid var(--sidebar-rule);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.16em;
  line-height: 1.4;
  text-transform: uppercase;
  color: #b3a9cc;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2::before {
  content: counter(section, decimal-leading-zero) " / ";
  color: #c4b5fd;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
  color: #e7e2f2;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
  color: #b0a7c6;
  font-size: 0.78rem;
}

[data-testid="stSidebar"] hr {
  border-color: var(--sidebar-rule);
}

[data-testid="stSidebar"] [data-testid="stExpander"] {
  margin-top: 1.7rem;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  margin-top: 1.2rem;
}

[data-testid="stSidebar"] [data-testid="stExpander"] details {
  background: #221a44;
  border-color: var(--sidebar-rule);
}

[data-testid="stSidebar"] [data-testid="stExpander"] summary {
  color: #f2effa;
}

[data-testid="stSidebar"] [data-baseweb="input"]:focus-within,
[data-testid="stSidebar"] [data-baseweb="textarea"]:focus-within {
  box-shadow: inset 0 0 0 1px #c4b5fd;
}
</style>
"""


_LOGO = Path(__file__).resolve().parent.parent / "assets" / "bifro-logo-light.png"


@lru_cache(maxsize=1)
def _logo_markup() -> str:
    """Embed the wordmark once. A missing file falls back to a text mark."""
    if not _LOGO.exists():
        return '<span class="bifro-wordmark">bifro</span>'
    data = base64.b64encode(_LOGO.read_bytes()).decode("ascii")
    return f'<img src="data:image/png;base64,{data}" alt="Bifro" />'


def apply_theme() -> None:
    """Inject the stylesheet. Call once, right after `st.set_page_config`."""
    st.markdown(_CSS, unsafe_allow_html=True)


def render_header() -> None:
    """Render the standard Bifro masthead above the app content."""
    st.markdown(
        f"""
        <header class="bifro-masthead">
          <a class="bifro-brand" href="https://bifro.ca" target="_blank" rel="noopener">
            {_logo_markup()}
            <span>Local Lead Generator</span>
          </a>
          <span class="bifro-tag">Open source · MIT</span>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the standard footer at the bottom of the page."""
    year = datetime.now().year
    st.markdown(
        f"""
        <footer class="bifro-footer">
          <p>Built and maintained by
            <a href="https://bifro.ca" target="_blank" rel="noopener">Bifro Tech Inc.</a>
            · MIT licensed
          </p>
          <p><a href="https://github.com/ag016/local-lead-generator"
            target="_blank" rel="noopener">Source on GitHub</a>
            · © {year} · Runs on your machine
          </p>
        </footer>
        """,
        unsafe_allow_html=True,
    )
