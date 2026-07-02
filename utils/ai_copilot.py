"""
utils/ai_copilot.py
AI Business Analyst powered by OpenRouter.
Builds a rich structured context from the uploaded dataset and sends it
to the LLM. Never hallucinates — only references provided metrics.
"""

from __future__ import annotations

import json
import requests
import streamlit as st

from config.settings import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    OPENROUTER_BASE_URL,
)


# ── Context builder ───────────────────────────────────────────────────────────

def _fmt(value, prefix="$", decimals=2) -> str:
    """Format a numeric value for context text."""
    try:
        v = float(value)
        if prefix == "$":
            if v >= 1_000_000:
                return f"${v/1_000_000:.2f}M"
            elif v >= 1_000:
                return f"${v/1_000:.1f}K"
            return f"${v:,.{decimals}f}"
        return f"{v:,.{decimals}f}"
    except (TypeError, ValueError):
        return str(value)


def build_ai_context(ctx: dict, forecast_metrics: dict | None = None) -> str:
    """
    Build a structured plaintext context for the LLM.
    Only includes sections for which real data exists.
    """
    rev  = ctx.get("revenue", {})
    cust = ctx.get("customer", {})
    cat  = ctx.get("category", {})
    prod = ctx.get("product", {})
    reg  = ctx.get("region", {})
    seg  = ctx.get("segment", {})
    trend = ctx.get("trend", {})
    growth = ctx.get("growth", {})
    rows = ctx.get("row_count", 0)

    lines = [
        "=== SALES DATASET ANALYTICS CONTEXT ===",
        f"Total Records: {rows:,}",
        "",
    ]

    # Revenue
    if rev:
        lines += [
            "--- REVENUE METRICS ---",
            f"Total Revenue: {_fmt(rev.get('total_revenue', 0))}",
            f"Total Profit: {_fmt(rev.get('total_profit', 0))}",
            f"Profit Margin: {rev.get('profit_margin', 0):.1f}%",
            f"Total Orders: {rev.get('total_orders', 0):,}",
            f"Avg Order Value: {_fmt(rev.get('avg_order_value', 0))}",
            f"Total Units Sold: {rev.get('total_quantity', 0):,}",
            f"Avg Discount: {rev.get('avg_discount', 0):.2f}",
            "",
        ]

    # Growth
    if growth:
        lines += [
            "--- GROWTH METRICS ---",
            f"Month-over-Month Growth: {growth.get('mom_growth_pct', 0):.1f}%",
            f"Year-over-Year Growth: {growth.get('yoy_growth_pct', 0):.1f}%",
            "",
        ]

    # Customer
    if cust:
        lines += [
            "--- CUSTOMER METRICS ---",
            f"Unique Customers: {cust.get('unique_customers', 0):,}",
            f"Top Customer: {cust.get('top_customer', 'N/A')} "
            f"({_fmt(cust.get('top_customer_revenue', 0))})",
            f"Avg Revenue per Customer: {_fmt(cust.get('avg_revenue_per_customer', 0))}",
        ]
        top10 = cust.get("top_10_customers")
        if top10 is not None and not top10.empty:
            lines.append("Top 10 Customers by Revenue:")
            for _, row in top10.iterrows():
                lines.append(f"  • {row['Customer']}: {_fmt(row['Revenue'])}")
        lines.append("")

    # Category
    if cat:
        lines += [
            "--- CATEGORY PERFORMANCE ---",
            f"Top Category: {cat.get('top_category', 'N/A')} "
            f"({_fmt(cat.get('top_category_revenue', 0))})",
        ]
        cat_rev = cat.get("category_revenue")
        if cat_rev is not None and not cat_rev.empty:
            lines.append("Revenue by Category:")
            for _, row in cat_rev.iterrows():
                lines.append(f"  • {row['Category']}: {_fmt(row['Revenue'])}")
        lines.append("")

    # Product
    if prod:
        lines += [
            "--- PRODUCT PERFORMANCE ---",
            f"Unique Products: {prod.get('unique_products', 0):,}",
            f"Top Product: {prod.get('top_product', 'N/A')} "
            f"({_fmt(prod.get('top_product_revenue', 0))})",
        ]
        top10p = prod.get("top_10_products")
        if top10p is not None and not top10p.empty:
            lines.append("Top 10 Products by Revenue:")
            for _, row in top10p.iterrows():
                lines.append(f"  • {row['Product']}: {_fmt(row['Revenue'])}")
        lines.append("")

    # Region
    if reg:
        lines += [
            "--- REGIONAL PERFORMANCE ---",
            f"Regions: {reg.get('unique_regions', 0)}",
            f"Top Region: {reg.get('top_region', 'N/A')} "
            f"({_fmt(reg.get('top_region_revenue', 0))})",
        ]
        reg_rev = reg.get("region_revenue")
        if reg_rev is not None and not reg_rev.empty:
            lines.append("Revenue by Region:")
            for _, row in reg_rev.iterrows():
                lines.append(f"  • {row['Region']}: {_fmt(row['Revenue'])}")
        lines.append("")

    # Segment
    if seg:
        seg_rev = seg.get("segment_revenue")
        if seg_rev is not None and not seg_rev.empty:
            lines += [
                "--- SEGMENT PERFORMANCE ---",
            ]
            for _, row in seg_rev.iterrows():
                lines.append(f"  • {row['Segment']}: {_fmt(row['Revenue'])}")
            lines.append("")

    # Monthly Trend
    if trend:
        monthly = trend.get("monthly_revenue")
        if monthly is not None and not monthly.empty:
            lines.append("--- MONTHLY REVENUE TREND ---")
            for _, row in monthly.tail(12).iterrows():
                lines.append(f"  {row['Month']}: {_fmt(row['Revenue'])}")
            lines.append("")

    # Forecast
    if forecast_metrics:
        lines += [
            "--- FORECAST SUMMARY ---",
            f"Forecast Method: {forecast_metrics.get('method', 'N/A')}",
            f"Forecast Period: {forecast_metrics.get('forecast_periods', 0)} days",
            f"Total Forecast Revenue: {_fmt(forecast_metrics.get('total_forecast_rev', 0))}",
            f"Daily Average Forecast: {_fmt(forecast_metrics.get('daily_avg_forecast', 0))}",
            f"Forecast Growth vs Run Rate: {forecast_metrics.get('growth_vs_run_rate', 0):.1f}%",
            "",
        ]

    lines.append("=== END OF CONTEXT ===")
    return "\n".join(lines)


# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert AI Business Analyst and Sales Intelligence Advisor embedded in a BI platform.

Your responsibilities:
- Answer questions ONLY using the analytics context provided. Never invent numbers.
- Provide actionable, executive-level business insights.
- Identify trends, risks, and revenue opportunities.
- Be concise but comprehensive.

ALWAYS structure your response exactly as:

Answer:
[Direct answer to the question]

Business Insights:
• [Insight 1]
• [Insight 2]
• [Insight 3]

Keep answers factual, data-driven, and professional. If a piece of information is not in the context, say so clearly instead of guessing."""


# ── API call ──────────────────────────────────────────────────────────────────

def ask_ai(
    question: str,
    analytics_context: str,
    chat_history: list[dict] | None = None,
) -> tuple[str, str]:
    """
    Send a question + context to the OpenRouter LLM.

    Returns:
        (answer, error_message)
        error_message is "" on success.
    """
    if not OPENROUTER_API_KEY:
        return "", (
            "OpenRouter API key not found. "
            "Add OPENROUTER_API_KEY to your .env file or Streamlit secrets."
        )

    messages: list[dict] = []

    # Include recent chat history (last 6 turns to stay within context limits)
    if chat_history:
        messages.extend(chat_history[-6:])

    # Inject context + question
    messages.append({
        "role": "user",
        "content": (
            f"Below is the live analytics context from the uploaded sales dataset.\n\n"
            f"{analytics_context}\n\n"
            f"Question: {question}"
        ),
    })

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        "max_tokens": 1024,
        "temperature": 0.3,
    }

    try:
        response = requests.post(
            OPENROUTER_BASE_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://ai-sales-copilot.streamlit.app",
                "X-Title": "AI Sales Analytics Copilot",
            },
            json=payload,
            timeout=45,
        )
        response.raise_for_status()
        data = response.json()
        answer = data["choices"][0]["message"]["content"].strip()
        return answer, ""
    except requests.exceptions.Timeout:
        return "", "Request timed out. Please try again."
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else "?"
        if status == 401:
            return "", "Invalid API key. Check your OPENROUTER_API_KEY."
        elif status == 429:
            return "", "Rate limit reached. Please wait a moment and try again."
        return "", f"API error {status}: {e}"
    except Exception as e:
        return "", f"Unexpected error: {e}"


# ── Executive summary generator ───────────────────────────────────────────────

def generate_executive_summary(analytics_context: str) -> tuple[str, str]:
    """Generate a structured executive summary from the dataset context."""
    question = (
        "Generate a comprehensive executive summary of this business's sales performance. "
        "Include: overall performance assessment, key strengths, areas of concern, "
        "top opportunities, and 3-5 strategic recommendations. "
        "Use a professional executive tone."
    )
    return ask_ai(question, analytics_context)
