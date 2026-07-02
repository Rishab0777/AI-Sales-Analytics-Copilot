"""
utils/exporter.py
Export utilities: filtered CSV, forecast Excel, executive summary text, full report.
"""

from __future__ import annotations

import io
import datetime
import pandas as pd


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialise a DataFrame to CSV bytes (UTF-8 with BOM for Excel compat)."""
    buf = io.BytesIO()
    df.to_csv(buf, index=False, encoding="utf-8-sig")
    return buf.getvalue()


def df_to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Data") -> bytes:
    """Serialise a DataFrame to Excel bytes."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return buf.getvalue()


def forecast_to_excel_bytes(
    historical: pd.DataFrame,
    forecast: pd.DataFrame,
    metrics: dict,
) -> bytes:
    """Export historical + forecast + metrics to a multi-sheet Excel."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        if not historical.empty:
            historical.rename(columns={"ds": "Date", "y": "Actual Sales"}).to_excel(
                writer, index=False, sheet_name="Historical"
            )
        if not forecast.empty:
            forecast.rename(columns={
                "ds": "Date",
                "yhat": "Forecast",
                "yhat_lower": "Lower Bound",
                "yhat_upper": "Upper Bound",
            }).to_excel(writer, index=False, sheet_name="Forecast")

        # Metrics sheet
        metrics_df = pd.DataFrame([{
            "Metric": k.replace("_", " ").title(),
            "Value": str(v),
        } for k, v in metrics.items()])
        metrics_df.to_excel(writer, index=False, sheet_name="Metrics")
    return buf.getvalue()


def build_text_report(
    ctx: dict,
    summary: str = "",
    forecast_metrics: dict | None = None,
) -> str:
    """Build a full plaintext business report."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    rev  = ctx.get("revenue", {})
    cust = ctx.get("customer", {})
    cat  = ctx.get("category", {})
    prod = ctx.get("product", {})
    reg  = ctx.get("region", {})
    growth = ctx.get("growth", {})

    def fmt(v, p="$"):
        try:
            v = float(v)
            if p == "$":
                return f"${v:,.2f}"
            return f"{v:,.2f}"
        except Exception:
            return str(v)

    lines = [
        "=" * 60,
        "  AI SALES ANALYTICS COPILOT",
        "  BUSINESS INTELLIGENCE REPORT",
        f"  Generated: {ts}",
        "=" * 60,
        "",
    ]

    if rev:
        lines += [
            "EXECUTIVE KPIs",
            "-" * 40,
            f"  Total Revenue      : {fmt(rev.get('total_revenue', 0))}",
            f"  Total Profit       : {fmt(rev.get('total_profit', 0))}",
            f"  Profit Margin      : {rev.get('profit_margin', 0):.1f}%",
            f"  Total Orders       : {rev.get('total_orders', 0):,}",
            f"  Avg Order Value    : {fmt(rev.get('avg_order_value', 0))}",
            f"  Total Units Sold   : {rev.get('total_quantity', 0):,}",
            "",
        ]

    if growth:
        lines += [
            "GROWTH METRICS",
            "-" * 40,
            f"  MoM Growth         : {growth.get('mom_growth_pct', 0):+.1f}%",
            f"  YoY Growth         : {growth.get('yoy_growth_pct', 0):+.1f}%",
            "",
        ]

    if cust:
        lines += [
            "CUSTOMER METRICS",
            "-" * 40,
            f"  Unique Customers   : {cust.get('unique_customers', 0):,}",
            f"  Top Customer       : {cust.get('top_customer', 'N/A')}",
            f"  Top Customer Rev   : {fmt(cust.get('top_customer_revenue', 0))}",
            f"  Avg Rev/Customer   : {fmt(cust.get('avg_revenue_per_customer', 0))}",
            "",
        ]

    if cat:
        cat_rev = cat.get("category_revenue")
        lines.append("CATEGORY PERFORMANCE")
        lines.append("-" * 40)
        if cat_rev is not None and not cat_rev.empty:
            for _, row in cat_rev.iterrows():
                lines.append(f"  {row['Category']}: {fmt(row['Revenue'])}")
        lines.append("")

    if prod:
        lines += [
            "PRODUCT PERFORMANCE",
            "-" * 40,
            f"  Unique Products    : {prod.get('unique_products', 0):,}",
            f"  Top Product        : {prod.get('top_product', 'N/A')}",
            f"  Top Product Rev    : {fmt(prod.get('top_product_revenue', 0))}",
            "",
        ]

    if reg:
        reg_rev = reg.get("region_revenue")
        lines.append("REGIONAL PERFORMANCE")
        lines.append("-" * 40)
        if reg_rev is not None and not reg_rev.empty:
            for _, row in reg_rev.iterrows():
                lines.append(f"  {row['Region']}: {fmt(row['Revenue'])}")
        lines.append("")

    if forecast_metrics:
        lines += [
            "FORECAST SUMMARY",
            "-" * 40,
            f"  Method             : {forecast_metrics.get('method', 'N/A')}",
            f"  Period             : {forecast_metrics.get('forecast_periods', 0)} days",
            f"  Total Forecast Rev : {fmt(forecast_metrics.get('total_forecast_rev', 0))}",
            f"  Daily Avg Forecast : {fmt(forecast_metrics.get('daily_avg_forecast', 0))}",
            f"  Growth vs Run Rate : {forecast_metrics.get('growth_vs_run_rate', 0):+.1f}%",
            "",
        ]

    if summary:
        lines += [
            "AI EXECUTIVE SUMMARY",
            "-" * 40,
            summary,
            "",
        ]

    lines += [
        "=" * 60,
        "  Report generated by AI Sales Analytics Copilot",
        "=" * 60,
    ]
    return "\n".join(lines)
