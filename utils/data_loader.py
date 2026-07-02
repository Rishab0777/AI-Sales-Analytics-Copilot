"""
utils/data_loader.py
Handles file upload, encoding detection, cleaning, and automatic column mapping.
"""

from __future__ import annotations

import io
import chardet
import numpy as np
import pandas as pd
import streamlit as st

from config.settings import (
    DATE_KEYWORDS, SALES_KEYWORDS, PROFIT_KEYWORDS,
    QUANTITY_KEYWORDS, DISCOUNT_KEYWORDS, CUSTOMER_KEYWORDS,
    PRODUCT_KEYWORDS, CATEGORY_KEYWORDS, SUBCATEGORY_KEYWORDS,
    REGION_KEYWORDS, STATE_KEYWORDS, SEGMENT_KEYWORDS,
)


# ── Column auto-detection ─────────────────────────────────────────────────────

def _match_column(columns: list[str], keywords: list[str]) -> str | None:
    """
    Return the first column whose normalised name matches any keyword.
    Normalisation: lower-case, strip spaces/underscores.
    """
    norm_cols = {c: c.lower().replace(" ", "_").replace("-", "_") for c in columns}
    for kw in keywords:
        kw_norm = kw.lower().replace(" ", "_").replace("-", "_")
        for orig, norm in norm_cols.items():
            if kw_norm == norm or kw_norm in norm:
                return orig
    return None


def detect_columns(df: pd.DataFrame) -> dict[str, str | None]:
    """
    Automatically detect semantic column roles from a DataFrame.
    Returns a mapping {role: column_name | None}.
    """
    cols = list(df.columns)
    return {
        "date":        _match_column(cols, DATE_KEYWORDS),
        "sales":       _match_column(cols, SALES_KEYWORDS),
        "profit":      _match_column(cols, PROFIT_KEYWORDS),
        "quantity":    _match_column(cols, QUANTITY_KEYWORDS),
        "discount":    _match_column(cols, DISCOUNT_KEYWORDS),
        "customer":    _match_column(cols, CUSTOMER_KEYWORDS),
        "product":     _match_column(cols, PRODUCT_KEYWORDS),
        "category":    _match_column(cols, CATEGORY_KEYWORDS),
        "subcategory": _match_column(cols, SUBCATEGORY_KEYWORDS),
        "region":      _match_column(cols, REGION_KEYWORDS),
        "state":       _match_column(cols, STATE_KEYWORDS),
        "segment":     _match_column(cols, SEGMENT_KEYWORDS),
    }


# ── File reading ──────────────────────────────────────────────────────────────

def _detect_encoding(raw: bytes) -> str:
    result = chardet.detect(raw)
    return result.get("encoding") or "utf-8"


def _read_csv(raw: bytes) -> pd.DataFrame:
    """Try common encodings and separators for CSV resilience."""
    encoding = _detect_encoding(raw)
    for enc in [encoding, "utf-8", "latin-1", "cp1252"]:
        for sep in [",", ";", "\t", "|"]:
            try:
                df = pd.read_csv(io.BytesIO(raw), encoding=enc, sep=sep, engine="python")
                if df.shape[1] > 1:
                    return df
            except Exception:
                continue
    raise ValueError("Unable to parse CSV file. Please check the format.")


def _read_excel(raw: bytes) -> pd.DataFrame:
    """Read the first non-empty sheet from an Excel workbook."""
    try:
        xl = pd.ExcelFile(io.BytesIO(raw))
        for sheet in xl.sheet_names:
            df = xl.parse(sheet)
            if not df.empty:
                return df
        raise ValueError("All Excel sheets are empty.")
    except Exception as e:
        raise ValueError(f"Unable to read Excel file: {e}")


# ── Cleaning ──────────────────────────────────────────────────────────────────

def clean_dataframe(df: pd.DataFrame, col_map: dict[str, str | None]) -> pd.DataFrame:
    """
    Clean and normalise the DataFrame using detected column roles.
    - Strip whitespace from string columns
    - Parse dates
    - Coerce numeric columns
    - Drop fully-duplicate rows
    - Fill minor NaN in numeric cols with 0
    """
    df = df.copy()

    # Strip whitespace from all column headers
    df.columns = [str(c).strip() for c in df.columns]

    # Strip string cell whitespace
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan, "None": np.nan})

    # Parse date column
    if col_map["date"]:
        try:
            df[col_map["date"]] = pd.to_datetime(df[col_map["date"]], infer_datetime_format=True, errors="coerce")
        except Exception:
            pass

    # Coerce numeric columns
    for role in ["sales", "profit", "quantity", "discount"]:
        col = col_map.get(role)
        if col and col in df.columns:
            df[col] = (
                df[col].astype(str)
                .str.replace(r"[,$€£¥%\s]", "", regex=True)
                .str.replace(",", "")
                .pipe(pd.to_numeric, errors="coerce")
            )
            df[col] = df[col].fillna(0)

    # Drop fully empty rows and duplicate rows
    df.dropna(how="all", inplace=True)
    df.drop_duplicates(inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# ── Public API ────────────────────────────────────────────────────────────────

def load_uploaded_file(uploaded_file) -> tuple[pd.DataFrame | None, dict, str]:
    """
    Main entry point.
    Returns (cleaned_df, col_map, error_message).
    error_message is "" on success.
    """
    if uploaded_file is None:
        return None, {}, "No file provided."

    try:
        raw = uploaded_file.read()
    except Exception as e:
        return None, {}, f"Failed to read file: {e}"

    if len(raw) == 0:
        return None, {}, "Uploaded file is empty."

    name = uploaded_file.name.lower()
    try:
        if name.endswith(".csv"):
            df = _read_csv(raw)
        elif name.endswith((".xlsx", ".xls")):
            df = _read_excel(raw)
        else:
            return None, {}, "Unsupported file type. Please upload CSV or XLSX."
    except ValueError as e:
        return None, {}, str(e)

    if df.empty or df.shape[0] == 0:
        return None, {}, "Dataset is empty after loading."

    if df.shape[1] < 2:
        return None, {}, "Dataset has fewer than 2 columns. Please check the file."

    col_map = detect_columns(df)
    df = clean_dataframe(df, col_map)

    if df.empty:
        return None, {}, "Dataset is empty after cleaning."

    return df, col_map, ""


def apply_filters(
    df: pd.DataFrame,
    col_map: dict,
    date_range: tuple | None = None,
    regions: list | None = None,
    categories: list | None = None,
    segments: list | None = None,
    products: list | None = None,
    customers: list | None = None,
) -> pd.DataFrame:
    """Apply sidebar filters to the DataFrame."""
    filtered = df.copy()

    if date_range and col_map.get("date") and col_map["date"] in filtered.columns:
        try:
            filtered[col_map["date"]] = pd.to_datetime(filtered[col_map["date"]], errors="coerce")
            start, end = date_range
            mask = (filtered[col_map["date"]].dt.date >= start) & \
                   (filtered[col_map["date"]].dt.date <= end)
            filtered = filtered[mask]
        except Exception:
            pass

    if regions and col_map.get("region") and col_map["region"] in filtered.columns:
        filtered = filtered[filtered[col_map["region"]].isin(regions)]

    if categories and col_map.get("category") and col_map["category"] in filtered.columns:
        filtered = filtered[filtered[col_map["category"]].isin(categories)]

    if segments and col_map.get("segment") and col_map["segment"] in filtered.columns:
        filtered = filtered[filtered[col_map["segment"]].isin(segments)]

    if products and col_map.get("product") and col_map["product"] in filtered.columns:
        filtered = filtered[filtered[col_map["product"]].isin(products)]

    if customers and col_map.get("customer") and col_map["customer"] in filtered.columns:
        filtered = filtered[filtered[col_map["customer"]].isin(customers)]

    return filtered.reset_index(drop=True)