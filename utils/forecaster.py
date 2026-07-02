"""
utils/forecaster.py
Sales forecasting using Facebook Prophet with sklearn LinearRegression fallback.
Handles small datasets, missing dates, invalid values, and all edge cases.
"""

from __future__ import annotations

import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


# ── Data prep ─────────────────────────────────────────────────────────────────

def _prepare_time_series(df: pd.DataFrame, col_map: dict) -> pd.DataFrame | None:
    """
    Build a daily aggregated time series DataFrame with columns [ds, y].
    Returns None if insufficient data.
    """
    datec = col_map.get("date")
    sc    = col_map.get("sales")

    if not datec or not sc:
        return None

    ts = df[[datec, sc]].copy()
    ts.columns = ["ds", "y"]
    ts["ds"] = pd.to_datetime(ts["ds"], errors="coerce")
    ts = ts.dropna(subset=["ds", "y"])
    ts = ts[ts["y"] >= 0]
    ts = ts.groupby("ds")["y"].sum().reset_index()
    ts = ts.sort_values("ds").reset_index(drop=True)

    if len(ts) < 10:
        return None

    return ts


# ── Prophet forecast ──────────────────────────────────────────────────────────

def _prophet_forecast(ts: pd.DataFrame, periods: int) -> pd.DataFrame:
    """Run Prophet forecast. Returns future DataFrame."""
    from prophet import Prophet  # type: ignore

    m = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.15,
        seasonality_prior_scale=10,
        interval_width=0.80,
    )
    m.fit(ts)
    future = m.make_future_dataframe(periods=periods, freq="D")
    forecast = m.predict(future)
    forecast["yhat"] = forecast["yhat"].clip(lower=0)
    forecast["yhat_lower"] = forecast["yhat_lower"].clip(lower=0)
    forecast["yhat_upper"] = forecast["yhat_upper"].clip(lower=0)
    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]


# ── sklearn fallback ──────────────────────────────────────────────────────────

def _sklearn_forecast(ts: pd.DataFrame, periods: int) -> pd.DataFrame:
    """Simple linear regression fallback when Prophet is unavailable."""
    from sklearn.linear_model import LinearRegression

    ts = ts.copy()
    ts["t"] = np.arange(len(ts))
    X = ts[["t"]].values
    y = ts["y"].values

    model = LinearRegression()
    model.fit(X, y)

    future_t = np.arange(len(ts), len(ts) + periods).reshape(-1, 1)
    last_date = ts["ds"].iloc[-1]
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=periods)
    pred = model.predict(future_t).clip(min=0)

    # Naive confidence band: ±15%
    return pd.DataFrame({
        "ds":         future_dates,
        "yhat":       pred,
        "yhat_lower": pred * 0.85,
        "yhat_upper": pred * 1.15,
    })


# ── Public API ────────────────────────────────────────────────────────────────

def run_forecast(
    df: pd.DataFrame,
    col_map: dict,
    periods: int = 90,
) -> tuple[pd.DataFrame, pd.DataFrame, dict, str]:
    """
    Run a sales forecast.

    Returns:
        historical  – aggregated historical ts (ds, y)
        forecast_df – future forecast rows (ds, yhat, yhat_lower, yhat_upper)
        metrics     – summary metrics dict
        error       – "" on success, error message on failure
    """
    ts = _prepare_time_series(df, col_map)
    if ts is None:
        return pd.DataFrame(), pd.DataFrame(), {}, \
               "Insufficient data for forecasting. Need at least 10 data points with valid dates and sales."

    try:
        forecast_full = _prophet_forecast(ts, periods)
        method = "Prophet"
    except Exception:
        try:
            hist_len = len(ts)
            last_date = ts["ds"].iloc[-1]
            future_only = _sklearn_forecast(ts, periods)
            # Reconstruct full Prophet-style output for historical
            forecast_full = pd.concat([
                ts.rename(columns={"y": "yhat"}).assign(
                    yhat_lower=ts["y"] * 0.85,
                    yhat_upper=ts["y"] * 1.15,
                ),
                future_only
            ], ignore_index=True)
            method = "Linear Regression (fallback)"
        except Exception as e:
            return pd.DataFrame(), pd.DataFrame(), {}, f"Forecast failed: {e}"

    # Split into historical and future
    historical = ts.copy()
    last_hist_date = ts["ds"].iloc[-1]
    future_fc = forecast_full[forecast_full["ds"] > last_hist_date].copy()

    if future_fc.empty:
        return historical, pd.DataFrame(), {}, "No future forecast generated."

    total_forecast_rev = float(future_fc["yhat"].sum())
    historical_total   = float(ts["y"].sum())
    historical_period_days = (ts["ds"].iloc[-1] - ts["ds"].iloc[0]).days or 1
    run_rate = historical_total / historical_period_days * periods
    growth_pct = ((total_forecast_rev - run_rate) / run_rate * 100) if run_rate else 0.0

    metrics = {
        "method":             method,
        "forecast_periods":   periods,
        "total_forecast_rev": total_forecast_rev,
        "daily_avg_forecast": float(future_fc["yhat"].mean()),
        "growth_vs_run_rate": growth_pct,
        "historical_rows":    len(ts),
        "forecast_rows":      len(future_fc),
    }

    return historical, future_fc, metrics, ""
