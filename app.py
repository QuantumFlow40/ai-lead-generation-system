"""Streamlit Web App for AI Lead Generation System.

Provides a clean web interface for non-technical users to discover prospects,
enrich data with AI, score leads, and generate personalized emails.
"""

import contextlib
import io
import json
import sys
import os

import pandas as pd
import streamlit as st

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(__file__))

from src.scraper import ProspectScraper
from src.enrichment import DataEnricher
from src.email_generator import EmailGenerator
from src.scoring import score_prospects
from src.utils import deduplicate_prospects, calculate_roi


# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Lead Generator",
    page_icon=":bar_chart:",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .tier-hot {
        background-color: #ff4b4b; color: white; padding: 2px 10px;
        border-radius: 12px; font-weight: 600; font-size: 0.85em;
    }
    .tier-warm {
        background-color: #ffa62b; color: white; padding: 2px 10px;
        border-radius: 12px; font-weight: 600; font-size: 0.85em;
    }
    .tier-cold {
        background-color: #4b8bff; color: white; padding: 2px 10px;
        border-radius: 12px; font-weight: 600; font-size: 0.85em;
    }
    .email-tone {
        background-color: #262730; color: #fafafa; padding: 2px 8px;
        border-radius: 8px; font-size: 0.8em; font-weight: 500;
    }
    div[data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("Lead Generator")
    st.caption("AI-powered prospecting tool")
    st.divider()

    # Filters
    st.subheader("Filters")
    industry = st.selectbox(
        "Industry",
        ["All", "SaaS", "E-commerce", "Consulting", "Technology"],
    )
    location = st.selectbox(
        "Location",
        ["All", "Munich", "Berlin", "Frankfurt", "Hamburg", "Stuttgart", "Cologne"],
    )
    job_title = st.selectbox(
        "Job Title",
        ["All", "CEO", "CTO", "Head of Sales", "VP of Marketing"],
    )
    num_prospects = st.slider("Number of prospects", 1, 20, 10)

    st.divider()

    # Options
    st.subheader("Options")
    enrich = st.checkbox("Enrich with AI", value=True)
    generate_emails = st.checkbox("Generate emails", value=True)
    score_leads = st.checkbox("Score leads", value=True)

    st.divider()

    # AI toggle
    use_ai = st.toggle("Use AI (requires API key)")
    api_key = None
    if use_ai:
        api_key = st.text_input("Anthropic API Key", type="password")
        if api_key:
            st.success("API key set", icon=":white_check_mark:")
        else:
            st.info("Enter your key above, or leave blank for demo mode.")

    st.divider()

    # Generate button
    generate_btn = st.button(
        "Generate Leads",
        type="primary",
        use_container_width=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("AI Lead Generation System")
st.caption("Turn cold leads into warm conversations with AI")

# ---------------------------------------------------------------------------
# Pipeline execution
# ---------------------------------------------------------------------------
if generate_btn:
    # Resolve "All" to None for the scraper filters
    ind = None if industry == "All" else industry
    loc = None if location == "All" else location
    jt = None if job_title == "All" else job_title
    key = api_key if (use_ai and api_key) else None

    progress = st.progress(0, text="Starting pipeline...")

    # ------ Step 1: Find Prospects ------
    progress.progress(10, text="Finding prospects...")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
        io.StringIO()
    ):
        scraper = ProspectScraper(
            industry=ind,
            job_title=jt,
            location=loc,
            limit=num_prospects,
        )
        prospects = scraper.find_prospects()
        prospects = deduplicate_prospects(prospects)

    if not prospects:
        st.error("No prospects found. Try different filter criteria.")
        st.stop()

    # ------ Step 2: Enrich ------
    if enrich:
        progress.progress(30, text="Enriching prospect data...")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
            io.StringIO()
        ):
            enricher = DataEnricher(api_key=key)
            prospects = enricher.enrich_prospects(prospects)

    # ------ Step 3: Score ------
    if score_leads:
        progress.progress(50, text="Scoring leads...")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
            io.StringIO()
        ):
            prospects = score_prospects(prospects)

    # ------ Step 4: Generate Emails ------
    email_results = []
    flat_emails = []
    if generate_emails:
        progress.progress(70, text="Generating personalized emails...")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(
            io.StringIO()
        ):
            generator = EmailGenerator(api_key=key, num_variants=5)
            email_results = generator.generate_emails(prospects)
        # Flatten for export
        for result in email_results:
            info = result["prospect_info"]
            for email in result["emails"]:
                flat_emails.append(
                    {
                        "company_name": info.get("company_name", ""),
                        "contact_name": info.get("contact_name", ""),
                        **email,
                    }
                )

    progress.progress(100, text="Done!")

    # Store results in session state so they persist across reruns
    st.session_state["prospects"] = prospects
    st.session_state["email_results"] = email_results
    st.session_state["flat_emails"] = flat_emails
    st.session_state["score_leads"] = score_leads
    st.session_state["generate_emails"] = generate_emails

# ---------------------------------------------------------------------------
# Display results (from session state)
# ---------------------------------------------------------------------------
if "prospects" in st.session_state:
    prospects = st.session_state["prospects"]
    email_results = st.session_state.get("email_results", [])
    flat_emails = st.session_state.get("flat_emails", [])
    scored = st.session_state.get("score_leads", False)
    emails_on = st.session_state.get("generate_emails", False)

    # --- ROI Metrics ---
    roi = calculate_roi(len(prospects))
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Prospects Found", len(prospects))
    col2.metric("Manual Time", f"{roi['manual_hours']}h")
    col3.metric("Automated Time", f"{roi['auto_hours']}h")
    col4.metric("Time Saved", f"{roi['time_saved_percent']}%")

    st.divider()

    # --- Prospect Table ---
    st.subheader("Prospects")

    # Build display dataframe
    display_cols = ["company_name", "contact_name", "job_title", "industry", "location", "email"]
    if scored:
        display_cols += ["lead_score", "lead_tier"]

    df = pd.DataFrame(prospects)[display_cols]
    rename_map = {
        "company_name": "Company",
        "contact_name": "Contact",
        "job_title": "Title",
        "industry": "Industry",
        "location": "Location",
        "email": "Email",
        "lead_score": "Score",
        "lead_tier": "Tier",
    }
    df = df.rename(columns=rename_map)

    if scored:
        # Color-coded tier badges
        def style_tier(val):
            colors = {
                "Hot": "background-color: #ff4b4b; color: white",
                "Warm": "background-color: #ffa62b; color: white",
                "Cold": "background-color: #4b8bff; color: white",
            }
            return colors.get(val, "")

        styled_df = df.style.map(style_tier, subset=["Tier"])
        st.dataframe(styled_df, use_container_width=True, hide_index=True)

        # Scoring summary
        dist = {"Hot": 0, "Warm": 0, "Cold": 0}
        for p in prospects:
            tier = p.get("lead_tier", "Cold")
            dist[tier] += 1
        scores = [p.get("lead_score", 0) for p in prospects]
        avg_score = sum(scores) / len(scores) if scores else 0

        sc1, sc2, sc3, sc4 = st.columns(4)
        sc1.metric("Avg Score", f"{avg_score:.0f}/100")
        sc2.metric(":red_circle: Hot", dist["Hot"])
        sc3.metric(":orange_circle: Warm", dist["Warm"])
        sc4.metric(":blue_circle: Cold", dist["Cold"])
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)

    # --- Emails Section ---
    if emails_on and email_results:
        st.divider()
        st.subheader("Generated Emails")

        for result in email_results:
            info = result["prospect_info"]
            label = f"{info.get('contact_name', 'N/A')} — {info.get('company_name', 'N/A')}"
            with st.expander(label):
                for email in result["emails"]:
                    st.markdown(
                        f"<span class='email-tone'>{email['tone']}</span>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Subject:** {email['subject']}")
                    st.text(email["body"])
                    st.divider()

    # --- Downloads ---
    st.divider()
    st.subheader("Export")

    dcol1, dcol2, dcol3, dcol4 = st.columns(4)

    # CSV - prospects
    csv_prospects = pd.DataFrame(prospects).to_csv(index=False)
    dcol1.download_button(
        label="Download Prospects (CSV)",
        data=csv_prospects,
        file_name="prospects.csv",
        mime="text/csv",
    )

    # JSON - prospects
    json_prospects = json.dumps(prospects, indent=2, ensure_ascii=False)
    dcol2.download_button(
        label="Download Prospects (JSON)",
        data=json_prospects,
        file_name="prospects.json",
        mime="application/json",
    )

    # CSV - emails
    if flat_emails:
        csv_emails = pd.DataFrame(flat_emails).to_csv(index=False)
        dcol3.download_button(
            label="Download Emails (CSV)",
            data=csv_emails,
            file_name="emails.csv",
            mime="text/csv",
        )

        json_emails = json.dumps(flat_emails, indent=2, ensure_ascii=False)
        dcol4.download_button(
            label="Download Emails (JSON)",
            data=json_emails,
            file_name="emails.json",
            mime="application/json",
        )
else:
    # Landing state
    st.info(
        "Configure your filters in the sidebar and click **Generate Leads** to get started."
    )
