"""Tests for the build_business_inputs helper in UI components."""

from unittest.mock import patch

import pandas as pd
import pytest
from pydantic import ValidationError

from src.data.demo import get_demo_business_inputs
from src.engine.forecast import FORECAST_COLUMNS, generate_monthly_forecast
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.ui.components import (
    build_business_inputs,
    render_forecast_table,
    render_scenario_comparison,
)

_VALID_KWARGS = dict(
    company_name="Test Co",
    starting_cash=500_000.0,
    starting_customers=100,
    monthly_arpu=200.0,
    churn_pct=2.5,
    cac=1_000.0,
    monthly_marketing_spend=10_000.0,
    gross_margin_pct=75.0,
    monthly_payroll=50_000.0,
    other_monthly_opex=5_000.0,
    projection_months=12,
)


def test_build_business_inputs_converts_churn_pct():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.monthly_churn == pytest.approx(0.025)


def test_build_business_inputs_converts_gross_margin_pct():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.gross_margin == pytest.approx(0.75)


def test_build_business_inputs_passes_through_other_fields():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.company_name == "Test Co"
    assert bi.starting_cash == 500_000.0
    assert bi.starting_customers == 100
    assert bi.monthly_arpu == 200.0
    assert bi.cac == 1_000.0
    assert bi.monthly_marketing_spend == 10_000.0
    assert bi.monthly_payroll == 50_000.0
    assert bi.other_monthly_opex == 5_000.0
    assert bi.projection_months == 12


def test_build_business_inputs_blank_company_name_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "company_name": "   "})


def test_build_business_inputs_zero_cac_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "cac": 0.0})


def test_build_business_inputs_negative_projection_months_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "projection_months": 0})


def test_build_business_inputs_churn_100_pct_is_valid():
    bi = build_business_inputs(**{**_VALID_KWARGS, "churn_pct": 100.0})
    assert bi.monthly_churn == pytest.approx(1.0)


def test_build_business_inputs_zero_churn_is_valid():
    bi = build_business_inputs(**{**_VALID_KWARGS, "churn_pct": 0.0})
    assert bi.monthly_churn == pytest.approx(0.0)


_ST_PATCH_TARGETS = [
    "src.ui.components.st.subheader",
    "src.ui.components.st.dataframe",
    "src.ui.components.st.download_button",
]


class TestRenderForecastTableDownload:
    def _forecast(self) -> pd.DataFrame:
        inputs = get_demo_business_inputs()
        return generate_monthly_forecast(inputs)

    def test_download_button_called_once(self):
        forecast = self._forecast()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_forecast_table(forecast)
            mock_btn.assert_called_once()

    def test_download_button_filename(self):
        forecast = self._forecast()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_forecast_table(forecast)
            _, kwargs = mock_btn.call_args
            assert kwargs["file_name"] == "runwayos_forecast.csv"

    def test_download_button_data_is_bytes(self):
        forecast = self._forecast()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_forecast_table(forecast)
            _, kwargs = mock_btn.call_args
            assert isinstance(kwargs["data"], bytes)

    def test_download_button_csv_contains_forecast_columns(self):
        forecast = self._forecast()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_forecast_table(forecast)
            _, kwargs = mock_btn.call_args
            header = kwargs["data"].decode("utf-8").splitlines()[0]
            for col in FORECAST_COLUMNS:
                assert col in header


class TestRenderScenarioComparisonDownload:
    def _comparison(self) -> pd.DataFrame:
        inputs = get_demo_business_inputs()
        scenarios = get_demo_scenarios()
        return compare_scenarios(inputs, scenarios)

    def test_download_button_called_once(self):
        comparison = self._comparison()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_scenario_comparison(comparison)
            mock_btn.assert_called_once()

    def test_download_button_filename(self):
        comparison = self._comparison()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_scenario_comparison(comparison)
            _, kwargs = mock_btn.call_args
            assert kwargs["file_name"] == "runwayos_scenario_comparison.csv"

    def test_download_button_data_is_bytes(self):
        comparison = self._comparison()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_scenario_comparison(comparison)
            _, kwargs = mock_btn.call_args
            assert isinstance(kwargs["data"], bytes)

    def test_download_button_csv_contains_scenario_column(self):
        comparison = self._comparison()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.dataframe"),
            patch("src.ui.components.st.download_button") as mock_btn,
        ):
            render_scenario_comparison(comparison)
            _, kwargs = mock_btn.call_args
            header = kwargs["data"].decode("utf-8").splitlines()[0]
            assert "scenario" in header
