"""
config/settings.py
Central configuration for AI Sales Analytics Copilot.
Loads from environment variables / Streamlit secrets with safe fallbacks.
"""

import streamlit as st
import os

def get_secret(key: str, default: str = "") -> str:
    """Retrieve a secret from Streamlit Cloud secrets or .env / environment."""
    # 1. Try Streamlit secrets (cloud deployment)
    try:
        return st.secrets[key]
    except Exception:
        pass
    # 2. Try environment variable (local .env via python-dotenv)
    return os.environ.get(key, default)


# ── API ──────────────────────────────────────────────────────────────────────
OPENROUTER_API_KEY: str = get_secret("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL: str = get_secret("OPENROUTER_MODEL", "openai/gpt-oss-20b:free")
OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"

# ── App ───────────────────────────────────────────────────────────────────────
APP_TITLE: str = "AI Sales Analytics Copilot"
APP_SUBTITLE: str = "BI + AI Platform for Sales Intelligence"
APP_VERSION: str = "1.0.0"
MAX_FILE_SIZE_MB: int = 50

# ── Column detection keyword maps ─────────────────────────────────────────────
DATE_KEYWORDS = [
    "date", "order_date", "sale_date", "transaction_date",
    "invoice_date", "ship_date", "created_at", "timestamp",
    "order date", "sale date", "transaction date",
]

SALES_KEYWORDS = [
    "sales", "revenue", "amount", "total", "value", "sales_amount",
    "order_amount", "transaction_amount", "total_sales", "net_sales",
    "gross_sales", "total_revenue", "order_value", "price", "income",
    "sales amount", "order amount",
]

PROFIT_KEYWORDS = [
    "profit", "net_profit", "gross_profit", "profit_margin",
    "margin", "net profit", "gross profit",
]

QUANTITY_KEYWORDS = [
    "quantity", "qty", "units", "count", "volume", "units_sold",
    "quantity ordered", "quantity sold",
]

DISCOUNT_KEYWORDS = [
    "discount", "discount_rate", "discount_amount", "promo",
    "discount rate",
]

CUSTOMER_KEYWORDS = [
    "customer", "customer_name", "client", "client_name",
    "buyer", "account", "customer name", "client name",
    "customer id", "customer_id",
]

PRODUCT_KEYWORDS = [
    "product", "product_name", "item", "sku", "product name",
    "item name", "product_id", "item_id",
]

CATEGORY_KEYWORDS = [
    "category", "cat", "product_category", "type",
    "product category", "item_category",
]

SUBCATEGORY_KEYWORDS = [
    "sub_category", "subcategory", "sub category",
    "product_sub_category", "sub_cat",
]

REGION_KEYWORDS = [
    "region", "territory", "zone", "area", "market",
]

STATE_KEYWORDS = [
    "state", "province", "state_code", "geo_state",
]

SEGMENT_KEYWORDS = [
    "segment", "customer_segment", "market_segment",
    "business_segment", "seg",
]

# ── Plotly theme colours ──────────────────────────────────────────────────────
CHART_COLORS = [
    "#00D4FF", "#7C3AED", "#10B981", "#F59E0B",
    "#EF4444", "#EC4899", "#14B8A6", "#F97316",
]

CHART_BG = "#111827"
CHART_PAPER_BG = "#0A0E1A"
CHART_FONT_COLOR = "#E2E8F0"
CHART_GRID_COLOR = "#1F2937"

# ── Forecast defaults ─────────────────────────────────────────────────────────
FORECAST_PERIODS = {
    "30 Days": 30,
    "60 Days": 60,
    "90 Days": 90,
    "180 Days": 180,
    "365 Days": 365,
}
