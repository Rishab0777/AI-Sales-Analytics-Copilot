"""
app.py
AI Sales Analytics Copilot — Main Entry Point.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

# Load .env before anything else (local dev only; Streamlit Cloud uses secrets)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import streamlit as st

from config.settings import APP_TITLE
from utils.data_loader import load_uploaded_file, apply_filters
from views.sidebar import render_sidebar
from views.overview import render_overview
from views.dashboard import render_dashboard
from views.forecast import render_forecast
from views.ai_copilot import render_ai_copilot
from views.download_center import render_download_center


# ── Page configuration ────────────────────────────────────────────────────────

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    /* ── Base ── */
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    /* ── Hide Streamlit chrome ── */
    #MainMenu { visibility: hidden; }
    footer    { visibility: hidden; }
    header    { visibility: hidden; }

    /* ── Main content area ── */
    .main .block-container {
        padding: 1.5rem 2rem 2rem 2rem;
        max-width: 1400px;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #080C14 !important;
        border-right: 1px solid #1F2937;
    }
    [data-testid="stSidebar"] .stRadio > div {
        gap: 0.15rem;
    }
    [data-testid="stSidebar"] .stRadio label {
        padding: 0.4rem 0.6rem;
        border-radius: 6px;
        font-size: 0.88rem;
        cursor: pointer;
        transition: background 0.2s;
    }
    [data-testid="stSidebar"] .stRadio label:hover {
        background: #1F2937;
    }

    /* ── Plotly charts ── */
    .js-plotly-plot .plotly .main-svg {
        border-radius: 8px;
    }

    /* ── Metric cards ── */
    [data-testid="metric-container"] {
        background: #111827;
        border: 1px solid #1F2937;
        border-radius: 10px;
        padding: 0.9rem 1rem;
    }
    [data-testid="metric-container"] label {
        color: #6B7280 !important;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-size: 1.5rem;
        font-weight: 800;
        color: #E2E8F0;
    }

    /* ── Buttons ── */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00D4FF, #7C3AED);
        border: none;
        color: white;
    }
    .stButton > button[kind="primary"]:hover {
        opacity: 0.9;
        transform: translateY(-1px);
    }

    /* ── File uploader ── */
    [data-testid="stFileUploader"] {
        border: 2px dashed #1F2937;
        border-radius: 12px;
        padding: 1rem;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: #00D4FF;
    }

    /* ── DataFrames ── */
    [data-testid="stDataFrame"] {
        border-radius: 8px;
        overflow: hidden;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background: #111827;
        border-radius: 8px;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background: #111827;
        border-radius: 8px;
        color: #9CA3AF;
        border: 1px solid #1F2937;
    }
    .stTabs [aria-selected="true"] {
        background: #1F2937;
        color: #00D4FF;
    }

    /* ── Info / warning / error boxes ── */
    [data-testid="stAlert"] {
        border-radius: 8px;
    }

    /* ── Dividers ── */
    hr {
        border-color: #1F2937;
        margin: 1.5rem 0;
    }

    /* ── Scrollbars ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #111827; }
    ::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #4B5563; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Session state initialisation ──────────────────────────────────────────────

def _init_session():
    defaults = {
        "df": None,
        "col_map": {},
        "chat_history": [],
        "exec_summary": "",
        "forecast_metrics": None,
        "_last_df_hash": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    _init_session()

    # ── Sidebar (handles upload + filters) ───────────────────────────────────
    selected_page, filters = render_sidebar(st.session_state["df"], st.session_state["col_map"])

    # ── File upload (delegated to overview but also processed here) ──────────
    # We always show the uploader on the overview page
    if "🏠" in selected_page:
        uploaded_file = render_overview(
            None, st.session_state["df"], st.session_state["col_map"], ""
        )
        if uploaded_file is not None:
            df, col_map, error = load_uploaded_file(uploaded_file)
            if error:
                st.error(f"⚠️ {error}")
            else:
                st.session_state["df"] = df
                st.session_state["col_map"] = col_map
                # Reset AI context on new upload
                st.session_state.pop("ai_context", None)
                st.session_state["chat_history"] = []
                st.session_state["exec_summary"] = ""
                st.session_state["forecast_metrics"] = None
                st.rerun()
        return  # overview handles its own display

    # ── Require data for all other pages ─────────────────────────────────────
    df_raw = st.session_state["df"]
    col_map = st.session_state["col_map"]

    if df_raw is None:
        st.info("👈 Please upload a dataset on the **🏠 Overview** page to get started.")
        return

    # ── Apply filters to get the active working DataFrame ────────────────────
    df = apply_filters(
        df_raw,
        col_map,
        date_range=filters.get("date_range"),
        regions=filters.get("regions"),
        categories=filters.get("categories"),
        segments=filters.get("segments"),
        products=filters.get("products"),
        customers=filters.get("customers"),
    )

    if df.empty:
        st.warning("⚠️ No data matches the current filters. Adjust the sidebar filters.")
        return

    # ── Route to pages ────────────────────────────────────────────────────────
    if "📊" in selected_page:
        render_dashboard(df, col_map)
    elif "🔮" in selected_page:
        render_forecast(df, col_map)
    elif "🤖" in selected_page:
        render_ai_copilot(df, col_map)
    elif "📥" in selected_page:
        render_download_center(df, col_map)


if __name__ == "__main__":
    main()
