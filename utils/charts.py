"""
utils/charts.py
Professional Plotly chart factory.
All charts use the dark executive theme defined in config/settings.py.
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from config.settings import (
    CHART_COLORS, CHART_BG, CHART_PAPER_BG,
    CHART_FONT_COLOR, CHART_GRID_COLOR,
)


# ── Base layout ───────────────────────────────────────────────────────────────

def _base_layout(title: str = "", height: int = 380) -> dict:
    return dict(
        title=dict(text=title, font=dict(color=CHART_FONT_COLOR, size=15)),
        paper_bgcolor=CHART_PAPER_BG,
        plot_bgcolor=CHART_BG,
        font=dict(color=CHART_FONT_COLOR, family="Inter, sans-serif"),
        height=height,
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(255,255,255,0.1)",
            borderwidth=1,
        ),
        xaxis=dict(
            gridcolor=CHART_GRID_COLOR,
            linecolor=CHART_GRID_COLOR,
            tickfont=dict(color=CHART_FONT_COLOR),
        ),
        yaxis=dict(
            gridcolor=CHART_GRID_COLOR,
            linecolor=CHART_GRID_COLOR,
            tickfont=dict(color=CHART_FONT_COLOR),
        ),
        colorway=CHART_COLORS,
    )


def _apply_base(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    fig.update_layout(**_base_layout(title, height))
    return fig


# ── Line Charts ───────────────────────────────────────────────────────────────

def revenue_trend_chart(monthly: pd.DataFrame) -> go.Figure:
    """Revenue trend area line chart."""
    if monthly.empty:
        return _empty_chart("No date data available")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["Month"],
        y=monthly["Revenue"],
        mode="lines+markers",
        name="Revenue",
        line=dict(color=CHART_COLORS[0], width=2.5),
        marker=dict(size=6, color=CHART_COLORS[0]),
        fill="tozeroy",
        fillcolor="rgba(0,212,255,0.08)",
    ))
    _apply_base(fig, "Monthly Revenue Trend")
    fig.update_xaxes(tickangle=-45)
    return fig


def weekly_revenue_chart(weekly: pd.DataFrame) -> go.Figure:
    if weekly.empty:
        return _empty_chart("No weekly data available")

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=weekly["Week"],
        y=weekly["Revenue"],
        marker_color=CHART_COLORS[1],
        name="Weekly Revenue",
    ))
    _apply_base(fig, "Weekly Revenue")
    fig.update_xaxes(tickangle=-45)
    return fig


# ── Bar Charts ────────────────────────────────────────────────────────────────

def revenue_by_category_chart(cat_rev: pd.DataFrame) -> go.Figure:
    if cat_rev is None or cat_rev.empty:
        return _empty_chart("No category data available")

    cat_rev = cat_rev.sort_values("Revenue", ascending=True).tail(12)
    fig = go.Figure(go.Bar(
        x=cat_rev["Revenue"],
        y=cat_rev["Category"],
        orientation="h",
        marker=dict(
            color=cat_rev["Revenue"],
            colorscale=[[0, CHART_COLORS[6]], [1, CHART_COLORS[0]]],
            showscale=False,
        ),
    ))
    _apply_base(fig, "Revenue by Category", height=350)
    return fig


def revenue_by_region_chart(reg_rev: pd.DataFrame) -> go.Figure:
    if reg_rev is None or reg_rev.empty:
        return _empty_chart("No region data available")

    fig = px.bar(
        reg_rev.sort_values("Revenue", ascending=False),
        x="Region", y="Revenue",
        color="Revenue",
        color_continuous_scale=["#7C3AED", "#00D4FF"],
    )
    _apply_base(fig, "Revenue by Region")
    fig.update_coloraxes(showscale=False)
    return fig


def revenue_by_segment_chart(seg_rev: pd.DataFrame) -> go.Figure:
    if seg_rev is None or seg_rev.empty:
        return _empty_chart("No segment data available")

    fig = px.pie(
        seg_rev,
        names="Segment",
        values="Revenue",
        hole=0.55,
        color_discrete_sequence=CHART_COLORS,
    )
    fig.update_traces(textinfo="label+percent", textfont_color=CHART_FONT_COLOR)
    _apply_base(fig, "Revenue by Segment")
    return fig


def top_products_chart(prod_rev: pd.DataFrame) -> go.Figure:
    if prod_rev is None or prod_rev.empty:
        return _empty_chart("No product data available")

    prod_rev = prod_rev.sort_values("Revenue", ascending=True)
    fig = go.Figure(go.Bar(
        x=prod_rev["Revenue"],
        y=prod_rev["Product"],
        orientation="h",
        marker_color=CHART_COLORS[2],
    ))
    _apply_base(fig, "Top Products by Revenue", height=380)
    return fig


def top_customers_chart(cust_rev: pd.DataFrame) -> go.Figure:
    if cust_rev is None or cust_rev.empty:
        return _empty_chart("No customer data available")

    cust_rev = cust_rev.sort_values("Revenue", ascending=True)
    fig = go.Figure(go.Bar(
        x=cust_rev["Revenue"],
        y=cust_rev["Customer"],
        orientation="h",
        marker_color=CHART_COLORS[3],
    ))
    _apply_base(fig, "Top Customers by Revenue", height=380)
    return fig


# ── Distribution Charts ───────────────────────────────────────────────────────

def sales_distribution_chart(df: pd.DataFrame, sales_col: str) -> go.Figure:
    if sales_col not in df.columns:
        return _empty_chart("No sales column detected")

    vals = df[sales_col].dropna()
    # Cap at 99th percentile to avoid extreme outlier distortion
    cap = float(vals.quantile(0.99))
    vals = vals[vals <= cap]

    fig = go.Figure(go.Histogram(
        x=vals,
        nbinsx=40,
        marker_color=CHART_COLORS[0],
        opacity=0.8,
    ))
    _apply_base(fig, "Sales Distribution")
    fig.update_xaxes(title_text="Order Value")
    fig.update_yaxes(title_text="Frequency")
    return fig


def customer_order_frequency_chart(df: pd.DataFrame, customer_col: str) -> go.Figure:
    if customer_col not in df.columns:
        return _empty_chart("No customer column detected")

    freq = df[customer_col].value_counts().head(20).reset_index()
    freq.columns = ["Customer", "Orders"]

    fig = go.Figure(go.Bar(
        x=freq["Customer"],
        y=freq["Orders"],
        marker_color=CHART_COLORS[4],
    ))
    _apply_base(fig, "Top 20 Customers by Order Count")
    fig.update_xaxes(tickangle=-45)
    return fig


# ── Forecast Charts ───────────────────────────────────────────────────────────

def forecast_chart(
    historical: pd.DataFrame,
    forecast: pd.DataFrame,
) -> go.Figure:
    """Combined historical + forecast area chart with confidence band."""
    fig = go.Figure()

    # Historical
    if not historical.empty:
        fig.add_trace(go.Scatter(
            x=historical["ds"],
            y=historical["y"],
            mode="lines",
            name="Historical",
            line=dict(color=CHART_COLORS[0], width=2),
        ))

    if not forecast.empty:
        # Confidence band
        fig.add_trace(go.Scatter(
            x=list(forecast["ds"]) + list(forecast["ds"])[::-1],
            y=list(forecast["yhat_upper"]) + list(forecast["yhat_lower"])[::-1],
            fill="toself",
            fillcolor="rgba(124,58,237,0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            name="Confidence Band",
            showlegend=True,
        ))
        # Forecast line
        fig.add_trace(go.Scatter(
            x=forecast["ds"],
            y=forecast["yhat"],
            mode="lines",
            name="Forecast",
            line=dict(color=CHART_COLORS[1], width=2.5, dash="dash"),
        ))

    _apply_base(fig, "Sales Forecast", height=420)
    return fig


# ── Utility ───────────────────────────────────────────────────────────────────

def _empty_chart(message: str = "No data available") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(color=CHART_FONT_COLOR, size=14),
    )
    fig.update_layout(**_base_layout())
    return fig
