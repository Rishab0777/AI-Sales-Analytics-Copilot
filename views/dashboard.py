"""
views/dashboard.py
Executive Dashboard — KPI cards, trend charts, and all visualisations.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from utils.bi_engine import build_full_context
from utils.charts import (
    revenue_trend_chart,
    weekly_revenue_chart,
    revenue_by_category_chart,
    revenue_by_region_chart,
    revenue_by_segment_chart,
    top_products_chart,
    top_customers_chart,
    sales_distribution_chart,
    customer_order_frequency_chart,
)


def _fmt_currency(v: float) -> str:
    if v >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    if v >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:,.2f}"


def _kpi_card(col, label: str, value: str, delta: str = "", colour: str = "#00D4FF"):
    with col:
        st.markdown(
            f"""
            <div style="
                background: #111827;
                border: 1px solid #1F2937;
                border-top: 3px solid {colour};
                border-radius: 10px;
                padding: 1rem 1.25rem;
                text-align: center;
                min-height: 90px;
            ">
                <p style="margin:0;font-size:0.72rem;color:#6B7280;
                          text-transform:uppercase;letter-spacing:0.08em;">{label}</p>
                <p style="margin:6px 0 0 0;font-size:1.5rem;font-weight:800;
                          color:{colour};line-height:1.1;">{value}</p>
                {"<p style='margin:4px 0 0 0;font-size:0.75rem;color:#9CA3AF;'>" + delta + "</p>" if delta else ""}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_dashboard(df: pd.DataFrame, col_map: dict):
    """Render the full executive dashboard."""
    if df is None or df.empty:
        st.warning("No data available. Please upload a dataset first.")
        return

    ctx = build_full_context(df, col_map)
    rev    = ctx["revenue"]
    cust   = ctx["customer"]
    cat    = ctx["category"]
    prod   = ctx["product"]
    reg    = ctx["region"]
    trend  = ctx["trend"]
    growth = ctx["growth"]

    st.markdown(
        "<h2 style='color:#E2E8F0;margin-bottom:0.25rem;'>📊 Executive Dashboard</h2>"
        "<p style='color:#6B7280;margin-top:0;font-size:0.85rem;'>"
        "Real-time KPIs derived from your uploaded dataset</p>",
        unsafe_allow_html=True,
    )

    # ── Row 1: Primary KPIs ──────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    _kpi_card(c1, "Total Revenue",  _fmt_currency(rev.get("total_revenue", 0)),    colour="#00D4FF")
    _kpi_card(c2, "Total Profit",   _fmt_currency(rev.get("total_profit", 0)),     colour="#10B981")
    _kpi_card(c3, "Total Orders",   f"{rev.get('total_orders', 0):,}",             colour="#7C3AED")
    _kpi_card(c4, "Unique Customers", f"{cust.get('unique_customers', 0):,}" if cust else "N/A", colour="#F59E0B")
    _kpi_card(c5, "Avg Order Value", _fmt_currency(rev.get("avg_order_value", 0)), colour="#EF4444")

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Row 2: Secondary KPIs ────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    _kpi_card(c1, "Profit Margin",   f"{rev.get('profit_margin', 0):.1f}%",               colour="#EC4899")
    _kpi_card(c2, "MoM Growth",      f"{growth.get('mom_growth_pct', 0):+.1f}%",          colour="#14B8A6")
    _kpi_card(c3, "YoY Growth",      f"{growth.get('yoy_growth_pct', 0):+.1f}%",          colour="#F97316")
    _kpi_card(c4, "Top Category",    cat.get("top_category", "N/A") if cat else "N/A",    colour="#00D4FF")
    _kpi_card(c5, "Top Region",      reg.get("top_region", "N/A") if reg else "N/A",      colour="#7C3AED")

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Row 3: More KPIs ─────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    _kpi_card(c1, "Top Product",   prod.get("top_product", "N/A") if prod else "N/A",     colour="#10B981")
    _kpi_card(c2, "Top Customer",  cust.get("top_customer", "N/A") if cust else "N/A",    colour="#F59E0B")
    _kpi_card(c3, "Total Units",   f"{rev.get('total_quantity', 0):,}",                   colour="#EF4444")
    _kpi_card(c4, "Avg Discount",  f"{rev.get('avg_discount', 0):.2f}",                   colour="#EC4899")
    _kpi_card(c5, "Unique Products", f"{prod.get('unique_products', 0):,}" if prod else "N/A", colour="#14B8A6")

    st.markdown("---")

    # ── Revenue Trend ─────────────────────────────────────────────────────────
    monthly = trend.get("monthly_revenue") if trend else None
    weekly  = trend.get("weekly_revenue")  if trend else None

    if monthly is not None:
        t1, t2 = st.columns([2, 1])
        with t1:
            st.plotly_chart(revenue_trend_chart(monthly), use_container_width=True)
        with t2:
            st.plotly_chart(weekly_revenue_chart(weekly if weekly is not None else pd.DataFrame()),
                            use_container_width=True)
    else:
        st.info("ℹ️ No date column detected — trend charts unavailable.")

    # ── Category & Region ────────────────────────────────────────────────────
    c1, c2 = st.columns(2)
    with c1:
        cat_rev = cat.get("category_revenue") if cat else None
        st.plotly_chart(revenue_by_category_chart(cat_rev if cat_rev is not None else pd.DataFrame()),
                        use_container_width=True)
    with c2:
        reg_rev = reg.get("region_revenue") if reg else None
        st.plotly_chart(revenue_by_region_chart(reg_rev if reg_rev is not None else pd.DataFrame()),
                        use_container_width=True)

    # ── Segment ──────────────────────────────────────────────────────────────
    seg = ctx.get("segment", {})
    seg_rev = seg.get("segment_revenue") if seg else None
    if seg_rev is not None and not seg_rev.empty:
        c1, c2 = st.columns([1, 2])
        with c1:
            st.plotly_chart(revenue_by_segment_chart(seg_rev), use_container_width=True)
        with c2:
            prod_rev = prod.get("top_10_products") if prod else None
            st.plotly_chart(top_products_chart(prod_rev if prod_rev is not None else pd.DataFrame()),
                            use_container_width=True)
    else:
        prod_rev = prod.get("top_10_products") if prod else None
        st.plotly_chart(top_products_chart(prod_rev if prod_rev is not None else pd.DataFrame()),
                        use_container_width=True)

    # ── Top Customers ────────────────────────────────────────────────────────
    cust_top10 = cust.get("top_10_customers") if cust else None
    if cust_top10 is not None and not cust_top10.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(top_customers_chart(cust_top10), use_container_width=True)
        with c2:
            sc = col_map.get("sales")
            if sc:
                st.plotly_chart(sales_distribution_chart(df, sc), use_container_width=True)
    else:
        sc = col_map.get("sales")
        if sc:
            st.plotly_chart(sales_distribution_chart(df, sc), use_container_width=True)

    # ── Customer order frequency ─────────────────────────────────────────────
    cc = col_map.get("customer")
    if cc:
        st.plotly_chart(customer_order_frequency_chart(df, cc), use_container_width=True)

    # ── Data Table ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📋 Filtered Dataset")
    st.caption(f"{len(df):,} rows after filters")
    st.dataframe(df, use_container_width=True, height=320)
