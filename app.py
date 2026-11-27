"""Local Lead Generator — Streamlit app."""

import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.niches import get_niche, list_niches  # noqa: E402
from config.settings import get_settings  # noqa: E402
from enrichment.scoring import score_lead  # noqa: E402
from enrichment.tech import check_ad_tech  # noqa: E402
from enrichment.visual import score_visual  # noqa: E402
from scrapers.maps import scrape_maps  # noqa: E402
from scrapers.web_search import scrape_web_articles  # noqa: E402
from utils.outreach import build_outreach_link  # noqa: E402
from utils.sheets import fetch_leads, sync_lead  # noqa: E402
from utils.site import enrich_website  # noqa: E402
from utils.theme import apply_theme, render_footer, render_header  # noqa: E402

STATUS_OPTIONS = [
    "New",
    "Contacted",
    "Interested",
    "Not interested",
    "Follow up",
    "Won",
    "Lost",
]

st.set_page_config(page_title="Local Lead Generator", layout="wide")
apply_theme()
render_header()


# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.header("Search")

    niche_options = list_niches()
    niche_labels = {f"{item['emoji']} {item['label']}": item["id"] for item in niche_options}
    chosen_label = st.selectbox("Niche", list(niche_labels.keys()))
    niche = get_niche(niche_labels[chosen_label])

    source = st.radio("Source", ["Google Maps", "Web search"], horizontal=False)
    location = st.text_input("Location", placeholder="e.g. Austin, TX")

    radius = 1500
    if source == "Google Maps":
        radius = st.slider("Radius (metres)", 500, 10000, 1500, step=500)

    terms = st.multiselect(
        "Search terms",
        options=niche["search_terms"],
        default=niche["search_terms"][:1],
    )
    custom_term = st.text_input("Add a custom term", placeholder="Optional")
    if custom_term.strip():
        terms = terms + [custom_term.strip()]

    st.header("Filters")
    require_ad_tech = st.checkbox(
        "Only businesses with ad tags",
        value=False,
        help="Keeps businesses whose site loads a Meta Pixel or Google tag.",
    )
    use_visual = st.checkbox(
        "Score photos with AI",
        value=bool(get_settings().ai_enabled),
        help="Requires a Gemini API key. Adds one call per business.",
    )
    min_visual = st.slider("Minimum visual score", 1, 10, 6, disabled=not use_visual)

    with st.expander("API keys", expanded=False):
        st.caption(
            "Read from `.env` by default. Values typed here stay in this session "
            "only and are never written to disk."
        )
        serper_override = st.text_input("Serper API key", type="password")
        gemini_override = st.text_input("Gemini API key", type="password")
        sheets_override = st.text_input("Sheets web app URL", type="password")

    st.caption("Scrape responsibly: check the source's terms and local outreach law.")


settings = get_settings(
    {
        "serper_api_key": serper_override,
        "gemini_api_key": gemini_override,
        "sheets_webapp_url": sheets_override,
    }
)


def outreach_link(row) -> str:
    return build_outreach_link(
        phone=row.get("Phone", ""),
        owner=row.get("Owner", ""),
        business=row.get("Name", ""),
        template=settings.outreach_message,
        niche=niche["label"],
        location=location,
        topic=settings.outreach_topic,
        sender=settings.outreach_sender_name,
        default_country_code=settings.default_country_code,
    )


# ─── CRM state ───────────────────────────────────────────────
if "interactions" not in st.session_state:
    st.session_state["interactions"] = {}
    if settings.sheets_enabled:
        with st.spinner("Loading existing leads from Google Sheets…"):
            for item in fetch_leads(settings.sheets_webapp_url, settings.request_timeout):
                phone = str(item.get("Phone", "") or "")
                if phone:
                    st.session_state["interactions"][phone] = item


def merge_crm_flags(records):
    interactions = st.session_state["interactions"]
    for record in records:
        saved = interactions.get(str(record.get("Phone", "")), {})
        record["Status"] = saved.get("Status", "New") or "New"
        record["Notes"] = saved.get("Notes", "") or ""
        record["Owner"] = saved.get("Owner") or record.get("Owner", "") or ""
        record["Lead Owner"] = saved.get("Lead Owner", "") or ""
    return records


st.title("Local Lead Generator")
st.caption(
    "Find local businesses, enrich them, score the promising ones, and keep a "
    "simple CRM. Everything runs on your machine."
)

# Setup state sits under the intro: on a phone the page should open on the
# product, not on a banner. `st.empty` keeps a single slot for later updates.
status_placeholder = st.empty()
if not settings.search_enabled:
    status_placeholder.warning(
        "No Serper API key configured. Add `SERPER_API_KEY` to `.env` or paste one in the sidebar."
    )
elif not settings.ai_enabled:
    status_placeholder.info(
        "Running without Gemini: visual scoring is off and leads use the deterministic score."
    )

search_tab, crm_tab = st.tabs(["Search", "CRM"])

with search_tab:
    run_search = st.button("Run search", type="primary", use_container_width=True)
    blocked = (
        not settings.search_enabled
        or not location.strip()
        or not terms
        or (source == "Web search" and not settings.ai_enabled)
    )

    # Validation reports the first problem and skips the run. It must not use
    # `st.stop()`: that ends the script before the CRM tab and the footer are
    # drawn, leaving the page half-built after a single bad click.
    if run_search:
        if not settings.search_enabled:
            st.error("A Serper API key is required.")
        elif not location.strip():
            st.error("Enter a location.")
        elif not terms:
            st.error("Choose at least one search term.")
        elif source == "Web search" and not settings.ai_enabled:
            st.error("Web search needs a Gemini API key to read the pages.")

    if run_search and not blocked:
        with st.spinner("Searching…"):
            try:
                if source == "Google Maps":
                    candidates = scrape_maps(
                        location.strip(),
                        radius,
                        terms,
                        settings.serper_api_key,
                        settings.request_timeout,
                    )
                else:
                    candidates = scrape_web_articles(
                        location.strip(),
                        terms,
                        settings.serper_api_key,
                        settings.gemini_api_key,
                        niche["blocked_domains"],
                        model=settings.gemini_model,
                    )
            except Exception as exc:  # noqa: BLE001
                st.error(f"Search failed: {exc}")
                st.stop()

        if not candidates:
            st.warning("No businesses found. Try a wider area or different terms.")
            st.stop()

        st.success(f"{len(candidates)} candidates found. Enriching…")

        progress = st.progress(0.0)
        enriched = []

        for index, lead in enumerate(candidates):
            tech = {"label": "Not checked"}
            if lead.get("Website"):
                tech = check_ad_tech(lead["Website"], settings.request_timeout)
                lead["Ad Tech"] = tech["label"]

                if require_ad_tech and tech["label"] in {"None found", "Could not load"}:
                    progress.progress((index + 1) / len(candidates))
                    continue

                site = enrich_website(
                    lead["Website"], niche["premium_keywords"], settings.request_timeout
                )
                lead["Owner"] = site.get("Owner", "")
                lead["Instagram"] = site.get("Instagram", "")
                lead["Emails"] = ", ".join(site.get("Emails", []))
                lead["Premium"] = site.get("Premium", "Unknown")

                if use_visual and settings.ai_enabled and lead.get("Photo_URLs"):
                    lead["Visual Score"] = score_visual(
                        lead["Photo_URLs"],
                        niche["visual_rubric"],
                        settings.gemini_api_key,
                        settings.gemini_model,
                        timeout=settings.request_timeout,
                    )
                    if (
                        isinstance(lead.get("Visual Score"), int)
                        and lead["Visual Score"] < min_visual
                    ):
                        progress.progress((index + 1) / len(candidates))
                        continue

            score, reason = score_lead(
                lead,
                niche["visual_rubric"],
                settings.gemini_api_key,
                settings.gemini_model,
            )
            lead["Score"] = score
            lead["Why"] = reason
            enriched.append(lead)
            progress.progress((index + 1) / len(candidates))

        progress.empty()

        if not enriched:
            st.error("Nothing survived the filters. Loosen them and try again.")
        else:
            frame = pd.DataFrame(merge_crm_flags(enriched))
            frame = frame.drop(columns=["Photo_URLs"], errors="ignore")
            frame["WhatsApp"] = frame.apply(outreach_link, axis=1)
            front = ["WhatsApp", "Name", "Phone", "Score", "Why", "Owner", "Status", "Notes"]
            frame = frame[
                [column for column in front if column in frame.columns]
                + [column for column in frame.columns if column not in front]
            ]
            st.session_state["leads"] = frame
            st.rerun()

    if "leads" in st.session_state and st.session_state["leads"] is not None:
        frame = st.session_state["leads"]
        st.success(f"{len(frame)} leads ready.")

        def save_edits():
            changes = st.session_state.get("lead_editor", {})
            for index, updates in changes.get("edited_rows", {}).items():
                try:
                    row = st.session_state["leads"].iloc[int(index)].to_dict()
                except (IndexError, ValueError):
                    continue
                row.update(updates)
                phone = str(row.get("Phone", ""))
                if not phone:
                    continue
                st.session_state["interactions"][phone] = row
                if settings.sheets_enabled:
                    sync_lead(row, settings.sheets_webapp_url, settings.request_timeout)
            if changes.get("edited_rows"):
                st.toast("Saved.")

        st.data_editor(
            frame,
            use_container_width=True,
            num_rows="dynamic",
            key="lead_editor",
            on_change=save_edits,
            column_config={
                "WhatsApp": st.column_config.LinkColumn("WhatsApp", display_text="Message"),
                "Website": st.column_config.LinkColumn("Website"),
                "Instagram": st.column_config.LinkColumn("Instagram"),
                "Status": st.column_config.SelectboxColumn(
                    "Status", options=STATUS_OPTIONS, required=True
                ),
                "Notes": st.column_config.TextColumn("Notes", width="large"),
                "Why": st.column_config.TextColumn("Why", width="large"),
            },
        )

        st.download_button(
            "Download CSV",
            frame.to_csv(index=False).encode("utf-8"),
            "leads.csv",
            "text/csv",
        )
        st.caption(
            "A short list is normal. The filters are designed to remove businesses "
            "that show no sign of investing in their own growth."
        )

with crm_tab:
    st.subheader("Tracked leads")
    crm_rows = list(st.session_state["interactions"].values())

    if not crm_rows:
        st.info("Nothing tracked yet. Run a search, set a status, and the lead appears here.")
    else:
        crm_frame = pd.DataFrame(crm_rows)
        for column in ("Notes", "Status", "Owner", "Lead Owner", "Phone", "Name"):
            if column not in crm_frame.columns:
                crm_frame[column] = ""
        crm_frame["Notes"] = crm_frame["Notes"].fillna("").astype(str)

        if "WhatsApp" not in crm_frame.columns:
            crm_frame["WhatsApp"] = crm_frame.apply(outreach_link, axis=1)

        st.caption(f"{len(crm_frame)} leads. Edits sync to Google Sheets when configured.")

        def save_crm_edits():
            changes = st.session_state.get("crm_editor", {})
            for index, updates in changes.get("edited_rows", {}).items():
                try:
                    row = crm_frame.loc[int(index)].to_dict()
                except (KeyError, ValueError):
                    continue
                row.update(updates)
                phone = str(row.get("Phone", ""))
                if not phone:
                    continue
                st.session_state["interactions"][phone] = row
                if settings.sheets_enabled:
                    sync_lead(row, settings.sheets_webapp_url, settings.request_timeout)
            if changes.get("edited_rows"):
                st.toast("CRM updated.")

        st.data_editor(
            crm_frame,
            use_container_width=True,
            num_rows="dynamic",
            key="crm_editor",
            on_change=save_crm_edits,
            column_config={
                "WhatsApp": st.column_config.LinkColumn("WhatsApp", display_text="Message"),
                "Website": st.column_config.LinkColumn("Website"),
                "Instagram": st.column_config.LinkColumn("Instagram"),
                "Status": st.column_config.SelectboxColumn(
                    "Status", options=STATUS_OPTIONS, required=True
                ),
                "Notes": st.column_config.TextColumn("Notes", width="large"),
            },
        )

        st.download_button(
            "Download CRM CSV",
            crm_frame.to_csv(index=False).encode("utf-8"),
            "crm.csv",
            "text/csv",
        )

render_footer()
