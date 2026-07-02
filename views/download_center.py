"""
views/download_center.py
Download Center — export filtered data, forecasts, and reports.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from utils.bi_engine import build_full_context
from utils.ai_copilot import build_ai_context, generate_executive_summary
from utils.exporter import (
    df_to_csv_bytes,
    df_to_excel_bytes,
    build_text_report,
)
from config.settings import OPENROUTER_API_KEY


def render_download_center(df: pd.DataFrame, col_map: dict):
    """Render the Download Center."""
    if df is None or df.empty:
        st.warning("⚠️ Please upload a dataset first.")
        return

    st.markdown(
        "<h2 style='color:#E2E8F0;margin-bottom:0.25rem;'>📥 Download Center</h2>"
        "<p style='color:#6B7280;margin-top:0;font-size:0.85rem;'>"
        "Export your data, forecasts, and AI-generated reports</p>",
        unsafe_allow_html=True,
    )

    ctx = build_full_context(df, col_map)
    forecast_metrics = st.session_state.get("forecast_metrics")

    # ── Section 1: Dataset exports ────────────────────────────────────────────
    st.markdown("### 📊 Dataset Exports")
    st.caption("Export the currently filtered / cleaned dataset")

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Filtered Dataset — CSV",
            data=df_to_csv_bytes(df),
            file_name="filtered_sales_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "⬇️ Filtered Dataset — Excel",
            data=df_to_excel_bytes(df, "Sales Data"),
            file_name="filtered_sales_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.markdown("---")

    # ── Section 2: Business Report ────────────────────────────────────────────
    st.markdown("### 📄 Business Intelligence Report")
    st.caption("Download a comprehensive KPI report in plain text")

    # Optionally include AI summary
    exec_summary = st.session_state.get("exec_summary", "")

    if OPENROUTER_API_KEY and not exec_summary:
        if st.button("✨ Generate AI Summary for Report"):
            with st.spinner("Generating executive summary…"):
                ai_ctx = build_ai_context(ctx, forecast_metrics)
                summary, err = generate_executive_summary(ai_ctx)
            if err:
                st.error(f"⚠️ {err}")
            else:
                st.session_state["exec_summary"] = summary
                exec_summary = summary
                st.success("Executive summary generated!")

    report_text = build_text_report(ctx, exec_summary, forecast_metrics)

    # Preview
    with st.expander("👁 Preview Report"):
        st.code(report_text, language="text")

    st.download_button(
        "⬇️ Download Business Report (.txt)",
        data=report_text.encode("utf-8"),
        file_name="sales_analytics_report.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.markdown("---")

    # ── Section 3: Forecast exports ───────────────────────────────────────────
    st.markdown("### 🔮 Forecast Exports")
    if not forecast_metrics:
        st.info("ℹ️ Run a forecast on the Forecast page first to enable forecast exports.")
    else:
        st.caption(
            f"Last forecast: **{forecast_metrics.get('forecast_periods', '?')} days** "
            f"using **{forecast_metrics.get('method', '?')}**"
        )
        st.markdown(
            f"- **Total Forecast Revenue:** "
            f"${forecast_metrics.get('total_forecast_rev', 0):,.2f}\n"
            f"- **Daily Average:** ${forecast_metrics.get('daily_avg_forecast', 0):,.2f}\n"
            f"- **Growth vs Run Rate:** {forecast_metrics.get('growth_vs_run_rate', 0):+.1f}%"
        )
        st.info("Go to the 🔮 Forecast page to run a new forecast and download the full forecast table.")

    st.markdown("---")

    # ── Section 4: Executive Summary text ────────────────────────────────────
    if exec_summary:
        st.markdown("### 🤖 AI Executive Summary")
        st.markdown(
            f"""<div style="
                background:#111827;border:1px solid #1F2937;
                border-left:3px solid #00D4FF;
                border-radius:8px;padding:1.2rem;
                white-space:pre-wrap;font-size:0.85rem;color:#E2E8F0;
            ">{exec_summary}</div>""",
            unsafe_allow_html=True,
        )
        st.download_button(
            "⬇️ Download Executive Summary (.txt)",
            data=exec_summary.encode("utf-8"),
            file_name="executive_summary.txt",
            mime="text/plain",
            use_container_width=True,
        )
