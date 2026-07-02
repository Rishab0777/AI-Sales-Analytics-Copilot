"""
utils/bi_engine.py
Business Intelligence Engine.
Calculates all KPIs, statistics, and insights that feed both the dashboard
and the AI Copilot context.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def safe_div(a: float, b: float, default: float = 0.0) -> float:
    """Safe division, returns default when b == 0."""
    return a / b if b else default


# ── Revenue Metrics ───────────────────────────────────────────────────────────

def compute_revenue_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Core revenue/sales KPIs."""
    sc = col_map.get("sales")
    pc = col_map.get("profit")
    qc = col_map.get("quantity")
    dc = col_map.get("discount")

    total_revenue = float(df[sc].sum()) if sc else 0.0
    total_profit  = float(df[pc].sum()) if pc else 0.0
    total_orders  = int(len(df))
    total_qty     = int(df[qc].sum()) if qc else 0
    avg_order     = safe_div(total_revenue, total_orders)
    avg_discount  = float(df[dc].mean()) if dc else 0.0
    profit_margin = safe_div(total_profit, total_revenue) * 100

    return {
        "total_revenue":   total_revenue,
        "total_profit":    total_profit,
        "total_orders":    total_orders,
        "total_quantity":  total_qty,
        "avg_order_value": avg_order,
        "avg_discount":    avg_discount,
        "profit_margin":   profit_margin,
    }


# ── Customer Metrics ──────────────────────────────────────────────────────────

def compute_customer_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Customer KPIs."""
    cc = col_map.get("customer")
    sc = col_map.get("sales")

    if not cc:
        return {}

    unique_customers = int(df[cc].nunique())
    if sc:
        rev_per_cust = df.groupby(cc)[sc].sum().sort_values(ascending=False)
        top_customer = str(rev_per_cust.index[0]) if not rev_per_cust.empty else "N/A"
        top_customer_rev = float(rev_per_cust.iloc[0]) if not rev_per_cust.empty else 0.0
        avg_revenue_per_customer = safe_div(float(df[sc].sum()), unique_customers)
        top_10 = rev_per_cust.head(10).reset_index()
        top_10.columns = ["Customer", "Revenue"]
    else:
        top_customer = "N/A"
        top_customer_rev = 0.0
        avg_revenue_per_customer = 0.0
        top_10 = pd.DataFrame()

    return {
        "unique_customers": unique_customers,
        "top_customer": top_customer,
        "top_customer_revenue": top_customer_rev,
        "avg_revenue_per_customer": avg_revenue_per_customer,
        "top_10_customers": top_10,
    }


# ── Category Metrics ──────────────────────────────────────────────────────────

def compute_category_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Category-level KPIs."""
    catc = col_map.get("category")
    sc   = col_map.get("sales")
    pc   = col_map.get("profit")

    if not catc:
        return {}

    result: dict = {"categories": list(df[catc].dropna().unique())}

    if sc:
        cat_rev = df.groupby(catc)[sc].sum().sort_values(ascending=False)
        result["category_revenue"] = cat_rev.reset_index().rename(
            columns={catc: "Category", sc: "Revenue"}
        )
        result["top_category"] = str(cat_rev.index[0]) if not cat_rev.empty else "N/A"
        result["top_category_revenue"] = float(cat_rev.iloc[0]) if not cat_rev.empty else 0.0

    if pc:
        cat_profit = df.groupby(catc)[pc].sum().sort_values(ascending=False)
        result["category_profit"] = cat_profit.reset_index().rename(
            columns={catc: "Category", pc: "Profit"}
        )

    return result


# ── Product Metrics ───────────────────────────────────────────────────────────

def compute_product_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Product-level KPIs."""
    prodc = col_map.get("product")
    sc    = col_map.get("sales")
    qc    = col_map.get("quantity")

    if not prodc:
        return {}

    unique_products = int(df[prodc].nunique())
    result = {"unique_products": unique_products}

    if sc:
        prod_rev = df.groupby(prodc)[sc].sum().sort_values(ascending=False)
        result["top_product"] = str(prod_rev.index[0]) if not prod_rev.empty else "N/A"
        result["top_product_revenue"] = float(prod_rev.iloc[0]) if not prod_rev.empty else 0.0
        result["top_10_products"] = prod_rev.head(10).reset_index().rename(
            columns={prodc: "Product", sc: "Revenue"}
        )

    if qc:
        prod_qty = df.groupby(prodc)[qc].sum().sort_values(ascending=False)
        result["top_product_by_qty"] = str(prod_qty.index[0]) if not prod_qty.empty else "N/A"

    return result


# ── Region Metrics ────────────────────────────────────────────────────────────

def compute_region_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Region-level KPIs."""
    regc = col_map.get("region")
    sc   = col_map.get("sales")

    if not regc:
        return {}

    unique_regions = int(df[regc].nunique())
    result = {
        "unique_regions": unique_regions,
        "regions": list(df[regc].dropna().unique()),
    }

    if sc:
        reg_rev = df.groupby(regc)[sc].sum().sort_values(ascending=False)
        result["top_region"] = str(reg_rev.index[0]) if not reg_rev.empty else "N/A"
        result["top_region_revenue"] = float(reg_rev.iloc[0]) if not reg_rev.empty else 0.0
        result["region_revenue"] = reg_rev.reset_index().rename(
            columns={regc: "Region", sc: "Revenue"}
        )

    return result


# ── Segment Metrics ───────────────────────────────────────────────────────────

def compute_segment_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Segment-level KPIs."""
    segc = col_map.get("segment")
    sc   = col_map.get("sales")

    if not segc:
        return {}

    result = {"segments": list(df[segc].dropna().unique())}

    if sc:
        seg_rev = df.groupby(segc)[sc].sum().sort_values(ascending=False)
        result["top_segment"] = str(seg_rev.index[0]) if not seg_rev.empty else "N/A"
        result["segment_revenue"] = seg_rev.reset_index().rename(
            columns={segc: "Segment", sc: "Revenue"}
        )

    return result


# ── Time / Trend Metrics ──────────────────────────────────────────────────────

def compute_trend_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Monthly, weekly, and growth trend metrics."""
    datec = col_map.get("date")
    sc    = col_map.get("sales")

    if not datec or not sc:
        return {}

    tmp = df[[datec, sc]].copy().dropna(subset=[datec])
    tmp[datec] = pd.to_datetime(tmp[datec], errors="coerce")
    tmp = tmp.dropna(subset=[datec])

    if tmp.empty:
        return {}

    # Monthly trend
    tmp["YearMonth"] = tmp[datec].dt.to_period("M")
    monthly = tmp.groupby("YearMonth")[sc].sum().reset_index()
    monthly["YearMonth"] = monthly["YearMonth"].astype(str)
    monthly.columns = ["Month", "Revenue"]

    # Weekly trend
    tmp["Week"] = tmp[datec].dt.to_period("W")
    weekly = tmp.groupby("Week")[sc].sum().reset_index()
    weekly["Week"] = weekly["Week"].astype(str)
    weekly.columns = ["Week", "Revenue"]

    # Growth: compare last full month to previous month
    growth_pct = 0.0
    if len(monthly) >= 2:
        last_rev = float(monthly["Revenue"].iloc[-1])
        prev_rev = float(monthly["Revenue"].iloc[-2])
        growth_pct = safe_div(last_rev - prev_rev, prev_rev) * 100

    # YoY
    tmp["Year"] = tmp[datec].dt.year
    yearly = tmp.groupby("Year")[sc].sum().reset_index()
    yearly.columns = ["Year", "Revenue"]

    return {
        "monthly_revenue": monthly,
        "weekly_revenue": weekly,
        "yearly_revenue": yearly,
        "mom_growth_pct": growth_pct,
        "date_min": tmp[datec].min(),
        "date_max": tmp[datec].max(),
    }


# ── Growth Metrics ────────────────────────────────────────────────────────────

def compute_growth_metrics(df: pd.DataFrame, col_map: dict) -> dict:
    """Period-over-period growth stats."""
    trend = compute_trend_metrics(df, col_map)
    if not trend:
        return {}

    monthly = trend.get("monthly_revenue", pd.DataFrame())
    if monthly.empty or len(monthly) < 2:
        return {"mom_growth_pct": 0.0, "yoy_growth_pct": 0.0}

    mom = trend.get("mom_growth_pct", 0.0)

    yearly = trend.get("yearly_revenue", pd.DataFrame())
    yoy = 0.0
    if not yearly.empty and len(yearly) >= 2:
        last_yr  = float(yearly["Revenue"].iloc[-1])
        prev_yr  = float(yearly["Revenue"].iloc[-2])
        yoy = safe_div(last_yr - prev_yr, prev_yr) * 100

    return {"mom_growth_pct": mom, "yoy_growth_pct": yoy}


# ── Master Context Builder ────────────────────────────────────────────────────

def build_full_context(df: pd.DataFrame, col_map: dict) -> dict:
    """
    Build the complete analytics context.
    Used by both the dashboard and the AI Copilot prompt.
    """
    return {
        "revenue":   compute_revenue_metrics(df, col_map),
        "customer":  compute_customer_metrics(df, col_map),
        "category":  compute_category_metrics(df, col_map),
        "product":   compute_product_metrics(df, col_map),
        "region":    compute_region_metrics(df, col_map),
        "segment":   compute_segment_metrics(df, col_map),
        "trend":     compute_trend_metrics(df, col_map),
        "growth":    compute_growth_metrics(df, col_map),
        "row_count": len(df),
        "col_map":   col_map,
    }
