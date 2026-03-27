"""AI Money Mentor — Streamlit entry point with navigation and landing page."""

import streamlit as st

st.set_page_config(page_title="AI Money Mentor", layout="wide")

# --- Session state initialization ---
# Preserve data across page switches (Requirement 9.3)
if "tax_wizard_inputs" not in st.session_state:
    st.session_state.tax_wizard_inputs = {}
if "tax_wizard_results" not in st.session_state:
    st.session_state.tax_wizard_results = None
if "health_inputs" not in st.session_state:
    st.session_state.health_inputs = {}
if "health_results" not in st.session_state:
    st.session_state.health_results = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home"

# --- Sidebar navigation ---
st.sidebar.title("AI Money Mentor")
page = st.sidebar.radio(
    "Navigate",
    ["Home", "Tax Wizard", "Money Health Score"],
    index=["Home", "Tax Wizard", "Money Health Score"].index(
        st.session_state.current_page
    ),
)
st.session_state.current_page = page

# --- Page routing ---
if page == "Home":
    st.title("Welcome to AI Money Mentor 🇮🇳")
    st.markdown(
        "Your free, AI-powered personal finance assistant for the Indian market."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🧾 Tax Wizard")
        st.write(
            "Compute your income tax under both Old and New regimes (FY 2025-26), "
            "discover missed deductions, and get personalised investment "
            "recommendations — all in one place."
        )
        if st.button("Go to Tax Wizard"):
            st.session_state.current_page = "Tax Wizard"
            st.rerun()

    with col2:
        st.subheader("💰 Money Health Score")
        st.write(
            "Answer a short questionnaire and receive a comprehensive financial "
            "wellness score across 6 dimensions, a radar chart, and your top 3 "
            "action items to improve your finances."
        )
        if st.button("Go to Money Health Score"):
            st.session_state.current_page = "Money Health Score"
            st.rerun()

elif page == "Tax Wizard":
    from pages.tax_wizard import render_tax_wizard
    render_tax_wizard()

elif page == "Money Health Score":
    from pages.health_score import render_health_score
    render_health_score()
