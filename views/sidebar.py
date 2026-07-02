"""
views/sidebar.py
Sidebar: navigation, file upload, and interactive filters.
Returns selected page and active filter state.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from config.settings import APP_TITLE, APP_VERSION


PAGES = [
    "🏠  Overview",
    "📊  Dashboard",
    "🔮  Forecast",
    "🤖  AI Copilot",
    "📥  Download Center",
]


def render_sidebar(df: pd.DataFrame | None, col_map: dict) -> tuple[str, dict]:
    """
    Render the sidebar.
    Returns (selected_page, filters_dict).
    """
    with st.sidebar:
        # ── Brand ────────────────────────────────────────────────────────────
        st.markdown(
            f"""
            <div style="
                padding: 1rem 0 0.5rem 0;
                border-bottom: 1px solid #1F2937;
                margin-bottom: 1rem;
            ">
                <p style="
                    font-size: 1.15rem;
                    font-weight: 700;
                    color: #00D4FF;
                    margin: 0;
                    letter-spacing: 0.5px;
                ">⚡ {APP_TITLE}</p>
                <p style="font-size: 0.7rem; color: #6B7280; margin: 2px 0 0 0;">
                    v{APP_VERSION} · BI + AI Platform
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Navigation ───────────────────────────────────────────────────────
        st.markdown("**Navigation**")
        selected = st.radio(
            "Navigate",
            PAGES,
            label_visibility="collapsed",
        )
        st.markdown("---")

        # ── Filters (only when data is loaded) ───────────────────────────────
        filters: dict = {
            "date_range": None,
            "regions": None,
            "categories": None,
            "segments": None,
            "products": None,
            "customers": None,
        }

        if df is None:
            st.info("Upload a dataset to enable filters.")
            return selected, filters

        st.markdown("**🎛️ Filters**")

        # Date range
        date_col = col_map.get("date")
        if date_col and date_col in df.columns:
            try:
                dates = pd.to_datetime(df[date_col], errors="coerce").dropna()
                if not dates.empty:
                    min_d = dates.min().date()
                    max_d = dates.max().date()
                    date_range = st.date_input(
                        "Date Range",
                        value=(min_d, max_d),
                        min_value=min_d,
                        max_value=max_d,
                    )
                    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
                        filters["date_range"] = date_range
                    else:
                        filters["date_range"] = (min_d, max_d)
            except Exception:
                pass
        def _multiselect(label: str, col_name: str | None, key: str):
            if col_name and col_name in df.columns:
                opts = sorted(df[col_name].dropna().unique().tolist())
                if opts:
                    sel = st.multiselect(label, opts, default=[], key=key)
                    return sel if sel else None
            return None

        filters["regions"]    = _multiselect("Region",   col_map.get("region"),   "flt_region")
        filters["categories"] = _multiselect("Category", col_map.get("category"), "flt_cat")
        filters["segments"]   = _multiselect("Segment",  col_map.get("segment"),  "flt_seg")
        filters["products"]   = _multiselect("Product",  col_map.get("product"),  "flt_prod")
        filters["customers"]  = _multiselect("Customer", col_map.get("customer"), "flt_cust")

        st.markdown("---")
        st.markdown(
            "<p style='font-size:0.7rem;color:#4B5563;text-align:center;'>"
            "AI Sales Analytics Copilot<br/>Built with Streamlit + OpenRouter"
            "</p>",
            unsafe_allow_html=True,
        )

    return selected, filters
