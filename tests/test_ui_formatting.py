"""Tests for src/ui/formatting.py helpers."""

import math

import pandas as pd
import pytest

from src.ui.formatting import (
    dataframe_to_csv_bytes,
    fmt_currency,
    fmt_float_or_na,
    fmt_month_or,
    fmt_optional_currency,
    fmt_ratio,
    int_or_none,
    nan_to_none,
)


class TestFmtCurrency:
    def test_positive(self):
        assert fmt_currency(1_234.56) == "$1,234.56"

    def test_zero(self):
        assert fmt_currency(0.0) == "$0.00"

    def test_negative(self):
        assert fmt_currency(-500.0) == "-$500.00"

    def test_large(self):
        assert fmt_currency(1_000_000.0) == "$1,000,000.00"


class TestFmtRatio:
    def test_normal(self):
        assert fmt_ratio(4.68) == "4.68x"

    def test_none(self):
        assert fmt_ratio(None) == "N/A"

    def test_zero(self):
        assert fmt_ratio(0.0) == "0.00x"


class TestFmtMonthOr:
    def test_integer(self):
        assert fmt_month_or(12, "fallback") == "Month 12"

    def test_none(self):
        assert fmt_month_or(None, "Exceeds horizon") == "Exceeds horizon"


class TestFmtOptionalCurrency:
    def test_value(self):
        assert fmt_optional_currency(250.0) == "$250.00"

    def test_none(self):
        assert fmt_optional_currency(None) == "N/A"


class TestFmtFloatOrNa:
    def test_with_suffix(self):
        assert fmt_float_or_na(8.33, " months") == "8.33 months"

    def test_none(self):
        assert fmt_float_or_na(None) == "N/A"

    def test_no_suffix(self):
        assert fmt_float_or_na(3.14) == "3.14"


class TestNanToNone:
    def test_none(self):
        assert nan_to_none(None) is None

    def test_nan(self):
        assert nan_to_none(float("nan")) is None

    def test_finite(self):
        assert nan_to_none(1.5) == pytest.approx(1.5)

    def test_zero(self):
        assert nan_to_none(0.0) == pytest.approx(0.0)


class TestIntOrNone:
    def test_none(self):
        assert int_or_none(None) is None

    def test_nan(self):
        assert int_or_none(math.nan) is None

    def test_float(self):
        assert int_or_none(5.9) == 5

    def test_int(self):
        assert int_or_none(12) == 12


class TestDataframeToCsvBytes:
    def _sample_df(self) -> pd.DataFrame:
        return pd.DataFrame({"month": [1, 2], "revenue": [1000.0, 1100.0]})

    def test_returns_bytes(self):
        result = dataframe_to_csv_bytes(self._sample_df())
        assert isinstance(result, bytes)

    def test_utf8_encoded(self):
        result = dataframe_to_csv_bytes(self._sample_df())
        decoded = result.decode("utf-8")
        assert "month" in decoded
        assert "revenue" in decoded

    def test_contains_expected_columns(self):
        df = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
        decoded = dataframe_to_csv_bytes(df).decode("utf-8")
        header = decoded.splitlines()[0]
        assert header == "a,b,c"

    def test_no_index_column(self):
        df = pd.DataFrame({"x": [10, 20]})
        decoded = dataframe_to_csv_bytes(df).decode("utf-8")
        assert decoded.startswith("x")

    def test_empty_dataframe(self):
        result = dataframe_to_csv_bytes(pd.DataFrame())
        assert isinstance(result, bytes)
