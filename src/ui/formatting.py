"""Presentation formatting helpers for the RunwayOS Streamlit UI."""

import pandas as pd


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Return a DataFrame serialised as UTF-8 encoded CSV bytes, without the index."""
    return df.to_csv(index=False).encode("utf-8")


def fmt_currency(value: float) -> str:
    """Return '$x,xxx.xx' or '-$x,xxx.xx' for negative values."""
    if value < 0:
        return f"-${abs(value):,.2f}"
    return f"${value:,.2f}"


def fmt_ratio(value: float | None) -> str:
    """Return 'x.xxX' ratio string, or 'N/A' for None."""
    if value is None:
        return "N/A"
    return f"{value:.2f}x"


def fmt_month_or(value: int | None, fallback: str) -> str:
    """Return 'Month N' for an integer month, or fallback for None."""
    if value is None:
        return fallback
    return f"Month {value}"


def fmt_optional_currency(value: float | None) -> str:
    """Return formatted currency or 'N/A' for None."""
    if value is None:
        return "N/A"
    return fmt_currency(value)


def fmt_float_or_na(value: float | None, suffix: str = "") -> str:
    """Return formatted float with optional suffix, or 'N/A' for None."""
    if value is None:
        return "N/A"
    return f"{value:,.2f}{suffix}"


def nan_to_none(value: object) -> float | None:
    """Return None when value is None or NaN (pandas stores None as NaN)."""
    if value is None:
        return None
    try:
        f = float(value)  # type: ignore[arg-type]
        return None if f != f else f  # NaN != NaN
    except (TypeError, ValueError):
        return None


def int_or_none(value: object) -> int | None:
    """Return int for finite numbers, else None (handles pandas NaN)."""
    if value is None:
        return None
    try:
        f = float(value)  # type: ignore[arg-type]
        return None if f != f else int(f)  # NaN != NaN
    except (TypeError, ValueError):
        return None
