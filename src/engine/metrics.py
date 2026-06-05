"""Core financial metric calculations for RunwayOS."""

import pandas as pd

from src.domain.models import BusinessInputs


def _require_columns(forecast: pd.DataFrame, *columns: str) -> None:
    """Raise ValueError if any required columns are absent from the forecast."""
    missing = [c for c in columns if c not in forecast.columns]
    if missing:
        raise ValueError(f"Forecast is missing required columns: {missing}")


def calculate_mrr(forecast: pd.DataFrame) -> pd.Series:
    """Return monthly recurring revenue per month as ending_customers * monthly_arpu."""
    _require_columns(forecast, "ending_customers", "monthly_arpu")
    return (forecast["ending_customers"] * forecast["monthly_arpu"]).rename("mrr")


def calculate_arr(forecast: pd.DataFrame) -> pd.Series:
    """Return annualised recurring revenue per month as MRR * 12."""
    return (calculate_mrr(forecast) * 12).rename("arr")


def calculate_burn_rate(forecast: pd.DataFrame) -> pd.Series:
    """Return monthly burn rate: max(0, -operating_result) per month."""
    _require_columns(forecast, "operating_result")
    return forecast["operating_result"].clip(upper=0).abs().rename("burn_rate")


def calculate_runway(forecast: pd.DataFrame) -> int | None:
    """Return the first month number where ending_cash <= 0, or None."""
    _require_columns(forecast, "ending_cash", "month")
    out_of_cash = forecast.loc[forecast["ending_cash"] <= 0, "month"]
    return int(out_of_cash.iloc[0]) if not out_of_cash.empty else None


def calculate_customer_lifetime(inputs: BusinessInputs) -> float | None:
    """Return customer lifetime in months (1 / monthly_churn).

    Returns None when monthly_churn is zero.
    """
    if inputs.monthly_churn == 0:
        return None
    return 1.0 / inputs.monthly_churn


def calculate_ltv(inputs: BusinessInputs) -> float | None:
    """Return customer LTV as monthly_arpu * gross_margin * customer_lifetime."""
    lifetime = calculate_customer_lifetime(inputs)
    if lifetime is None:
        return None
    return inputs.monthly_arpu * inputs.gross_margin * lifetime


def calculate_ltv_to_cac(inputs: BusinessInputs) -> float | None:
    """Return the LTV to CAC ratio, or None when LTV cannot be computed."""
    ltv = calculate_ltv(inputs)
    if ltv is None:
        return None
    return ltv / inputs.cac


def calculate_cac_payback_period(inputs: BusinessInputs) -> float | None:
    """Return months to recover CAC via gross margin; None when denominator is zero."""
    denominator = inputs.monthly_arpu * inputs.gross_margin
    if denominator == 0:
        return None
    return inputs.cac / denominator


def calculate_sustainable_break_even(forecast: pd.DataFrame) -> int | None:
    """Return the first month of the first run of 3+ consecutive profitable months.

    A month is profitable when operating_result > 0. Exactly zero does not qualify.
    Returns None when no such run exists in the forecast horizon.
    """
    _require_columns(forecast, "operating_result", "month")
    consecutive = 0
    run_start_month = 0
    for is_positive, month in zip(forecast["operating_result"] > 0, forecast["month"]):
        if is_positive:
            if consecutive == 0:
                run_start_month = int(month)
            consecutive += 1
            if consecutive >= 3:
                return run_start_month
        else:
            consecutive = 0
    return None


def calculate_funding_required(forecast: pd.DataFrame) -> float:
    """Return the absolute value of the most negative ending_cash, else 0.0."""
    _require_columns(forecast, "ending_cash")
    min_cash = forecast["ending_cash"].min()
    return float(abs(min_cash)) if min_cash < 0 else 0.0


def calculate_cumulative_revenue(forecast: pd.DataFrame) -> pd.Series:
    """Return the running cumulative total of the revenue column."""
    _require_columns(forecast, "revenue")
    return forecast["revenue"].cumsum().rename("cumulative_revenue")


def calculate_cumulative_operating_result(forecast: pd.DataFrame) -> pd.Series:
    """Return the running cumulative total of the operating_result column."""
    _require_columns(forecast, "operating_result")
    return forecast["operating_result"].cumsum().rename("cumulative_operating_result")
