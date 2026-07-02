"""
views/overview.py
Welcome / upload page with dataset preview and column detection display.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd


def _metric_card(label: str, value: str, colour: str = "#00D4FF") -> str:
    return f"""
    <div style="
        background:#111827;
        border:1px solid #1F2937;
        border-left: 3px solid {colour};
        border-radius:8px;
        padding:0.9rem 1.1rem;
        margin-bottom:0.5rem;
    ">
        <p style="margin:0;font-size:0.72rem;color:#6B7280;text-transform:uppercase;
                  letter-spacing:0.05em;">{label}</p>
        <p style="margin:4px 0 0 0;font-size:1.1rem;font-weight:700;color:{colour};">
            {value}
        </p>
    </div>
    """


def render_overview(uploaded_file, df: pd.DataFrame | None, col_map: dict, error: str):
    """Render the overview / upload page."""

    # ── Hero ────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #0A0E1A 0%, #111827 100%);
            border: 1px solid #1F2937;
            border-radius: 12px;
            padding: 2rem 2.5rem;
            margin-bottom: 1.5rem;
        ">
            <h1 style="
                font-size: 2rem;
                font-weight: 800;
                color: #E2E8F0;
                margin: 0 0 0.5rem 0;
            ">⚡ AI Sales Analytics Copilot</h1>
            <p style="font-size: 1rem; color: #9CA3AF; margin: 0;">
                Upload your sales data and get instant KPI dashboards, AI-powered insights,
                revenue forecasts, and executive reports — no code required.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Upload ───────────────────────────────────────────────────────────────
    st.markdown("### 📂 Upload Your Dataset")
    st.caption("Supports CSV and XLSX · Max 50 MB · Auto column detection")

    file = st.file_uploader(
        "Drop your sales file here",
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
    )

    if file is None and df is None:
        # Feature showcase when no data loaded
        st.markdown("---")
        st.markdown("### What you get")
        cols = st.columns(3)
        features = [
            ("📊", "Executive Dashboard", "Total revenue, profit, orders, customers, growth KPIs"),
            ("🔮", "AI Forecasting", "30 to 365-day sales forecasts with confidence bands"),
            ("🤖", "AI Copilot", "Ask any business question — answered from your data"),
            ("📈", "Interactive Charts", "Revenue trends, category, region, product analysis"),
            ("🎛️", "Smart Filters", "Slice by date, region, category, segment, customer"),
            ("📥", "Export Center", "Download filtered data, forecasts, and executive reports"),
        ]
        for i, (icon, title, desc) in enumerate(features):
            with cols[i % 3]:
                st.markdown(
                    f"""<div style="
                        background:#111827;border:1px solid #1F2937;
                        border-radius:8px;padding:1rem;margin-bottom:0.8rem;
                    ">
                        <p style="font-size:1.5rem;margin:0;">{icon}</p>
                        <p style="font-weight:700;color:#E2E8F0;margin:4px 0;">{title}</p>
                        <p style="font-size:0.8rem;color:#6B7280;margin:0;">{desc}</p>
                    </div>""",
                    unsafe_allow_html=True,
                )
        return file

    if error:
        st.error(f"⚠️ {error}")
        return file

    if df is None:
        return file

    # ── Dataset loaded ────────────────────────────────────────────────────────
    st.success(f"✅ Dataset loaded — {len(df):,} rows × {len(df.columns)} columns")

    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rows", f"{len(df):,}")
    col2.metric("Columns", f"{len(df.columns)}")
    col3.metric("Missing %",
                f"{(df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100):.1f}%")
    col4.metric("Duplicates Removed", "✓")

    st.markdown("---")

    # Column mapping display
    st.markdown("### 🔍 Auto-Detected Column Mapping")
    detected = {k: v for k, v in col_map.items() if v is not None}
    missing  = {k: "Not found" for k, v in col_map.items() if v is None}

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Detected columns:**")
        for role, col in detected.items():
            st.markdown(
                f"<span style='color:#10B981'>✓</span> **{role.capitalize()}** → `{col}`",
                unsafe_allow_html=True,
            )
    with c2:
        if missing:
            st.markdown("**Not detected:**")
            for role in missing:
                st.markdown(
                    f"<span style='color:#6B7280'>–</span> {role.capitalize()}",
                    unsafe_allow_html=True,
                )

    st.markdown("---")

    # Data preview
    st.markdown("### 📋 Data Preview")
    st.dataframe(
        df.head(100),
        use_container_width=True,
        height=300,
    )

    return file
