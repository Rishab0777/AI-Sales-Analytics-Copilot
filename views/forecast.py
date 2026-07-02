"""
views/forecast.py
Sales Forecasting page — Prophet-powered with sklearn fallback.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from config.settings import FORECAST_PERIODS
from utils.forecaster import run_forecast
from utils.charts import forecast_chart
from utils.exporter import forecast_to_excel_bytes, df_to_csv_bytes


def _fmt(v: float) -> str:
    if v >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    if v >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:,.2f}"


def render_forecast(df: pd.DataFrame, col_map: dict):
    """Render the forecasting page."""
    if df is None or df.empty:
        st.warning("⚠️ Please upload a dataset first.")
        return

    st.markdown(
        "<h2 style='color:#E2E8F0;margin-bottom:0.25rem;'>🔮 Sales Forecast</h2>"
        "<p style='color:#6B7280;margin-top:0;font-size:0.85rem;'>"
        "AI-powered revenue forecasting with confidence bands</p>",
        unsafe_allow_html=True,
    )

    if not col_map.get("date"):
        st.error("⚠️ No date column detected in your dataset. Forecasting requires a date column.")
        return

    if not col_map.get("sales"):
        st.error("⚠️ No sales/revenue column detected. Forecasting requires a sales column.")
        return

    # ── Settings ─────────────────────────────────────────────────────────────
    c1, c2 = st.columns([1, 3])
    with c1:
        period_label = st.selectbox(
            "Forecast Period",
            list(FORECAST_PERIODS.keys()),
            index=2,
        )
        periods = FORECAST_PERIODS[period_label]

        run_btn = st.button("🚀 Run Forecast", type="primary", use_container_width=True)

    with c2:
        st.info(
            f"ℹ️ **Forecast method:** Facebook Prophet (neural time-series) with "
            f"linear regression fallback for small datasets.\n\n"
            f"Generating **{periods}-day** forecast from your sales history. "
            f"The confidence band represents 80% prediction interval."
        )

    if not run_btn:
        # Show hint on first load
        st.markdown("---")
        st.markdown(
            "<div style='text-align:center;padding:3rem;color:#4B5563;'>"
            "<p style='font-size:2rem;'>🔮</p>"
            "<p>Configure settings above and click <strong>Run Forecast</strong></p>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    # ── Run forecast ──────────────────────────────────────────────────────────
    with st.spinner("Building forecast model…"):
        historical, forecast, metrics, error = run_forecast(df, col_map, periods)

    if error:
        st.error(f"⚠️ {error}")
        return

    if forecast.empty:
        st.warning("⚠️ Forecast returned no future values. Please check your data has enough history.")
        return

    # ── KPI Row ──────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Forecast Revenue", _fmt(metrics.get("total_forecast_rev", 0)))
    c2.metric("Daily Avg Forecast", _fmt(metrics.get("daily_avg_forecast", 0)))
    growth = metrics.get("growth_vs_run_rate", 0.0)
    c3.metric(
        "Growth vs Run Rate",
        f"{growth:+.1f}%",
        delta=f"{'↑' if growth >= 0 else '↓'} vs prior period",
        delta_color="normal",
    )
    c4.metric("Method", metrics.get("method", "N/A"))

    st.markdown("---")

    # ── Chart ─────────────────────────────────────────────────────────────────
    fig = forecast_chart(historical, forecast)
    st.plotly_chart(fig, use_container_width=True)

    # ── Insights ─────────────────────────────────────────────────────────────
    st.markdown("### 📌 Forecast Insights")
    fcol1, fcol2 = st.columns(2)

    total_hist = float(historical["y"].sum()) if not historical.empty else 0.0
    total_fc   = metrics.get("total_forecast_rev", 0.0)
    daily_hist = total_hist / max(len(historical), 1)
    daily_fc   = metrics.get("daily_avg_forecast", 0.0)

    with fcol1:
        st.markdown(
            f"""
            <div style="background:#111827;border:1px solid #1F2937;
                        border-left:3px solid #00D4FF;border-radius:8px;padding:1rem;">
                <p style="color:#6B7280;font-size:0.75rem;margin:0;">HISTORICAL AVG/DAY</p>
                <p style="color:#00D4FF;font-size:1.3rem;font-weight:700;margin:4px 0 0 0;">
                    {_fmt(daily_hist)}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with fcol2:
        st.markdown(
            f"""
            <div style="background:#111827;border:1px solid #1F2937;
                        border-left:3px solid #7C3AED;border-radius:8px;padding:1rem;">
                <p style="color:#6B7280;font-size:0.75rem;margin:0;">FORECAST AVG/DAY</p>
                <p style="color:#7C3AED;font-size:1.3rem;font-weight:700;margin:4px 0 0 0;">
                    {_fmt(daily_fc)}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(f"""
    **Key Findings:**
    - The model projects **{_fmt(total_fc)}** in revenue over the next **{periods} days**.
    - Daily average forecast of **{_fmt(daily_fc)}** vs historical **{_fmt(daily_hist)}**.
    - Growth trajectory vs run rate: **{growth:+.1f}%**
    - Confidence band represents ±15–20% prediction interval.
    """)

    # ── Forecast table ───────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📋 Forecast Data Table")
    display_fc = forecast.copy()
    display_fc["ds"] = pd.to_datetime(display_fc["ds"]).dt.strftime("%Y-%m-%d")
    display_fc.columns = ["Date", "Forecast", "Lower Bound", "Upper Bound"]
    for col in ["Forecast", "Lower Bound", "Upper Bound"]:
        display_fc[col] = display_fc[col].map(lambda x: f"${x:,.2f}")
    st.dataframe(display_fc, use_container_width=True, height=300)

    # ── Downloads ─────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📥 Export Forecast")
    dc1, dc2 = st.columns(2)
    with dc1:
        st.download_button(
            "⬇️ Download Forecast CSV",
            data=df_to_csv_bytes(forecast),
            file_name=f"forecast_{periods}days.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with dc2:
        st.download_button(
            "⬇️ Download Forecast Excel",
            data=forecast_to_excel_bytes(historical, forecast, metrics),
            file_name=f"forecast_{periods}days.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    # Store for AI context
    st.session_state["forecast_metrics"] = metrics
