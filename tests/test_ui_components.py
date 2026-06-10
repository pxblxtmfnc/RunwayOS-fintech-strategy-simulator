"""Tests for the build_business_inputs helper in UI components."""

from unittest.mock import MagicMock, patch

import pandas as pd
import pytest
from pydantic import ValidationError

from src.data.demo import get_demo_business_inputs
from src.engine.forecast import FORECAST_COLUMNS, generate_monthly_forecast
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.ui.components import (
    _kpi_card,
    build_business_inputs,
    render_forecast_charts,
    render_forecast_table,
    render_hero,
    render_key_metrics,
    render_scenario_charts,
    render_scenario_comparison,
    render_strategy_insights,
    render_strategy_memo,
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


def _mock_col() -> MagicMock:
    """Return a MagicMock that supports context manager protocol."""
    col = MagicMock()
    col.__enter__ = MagicMock(return_value=col)
    col.__exit__ = MagicMock(return_value=False)
    return col


class TestKpiCard:
    def test_contains_label_and_value(self):
        html = _kpi_card("Runway", "Month 12")
        assert "Runway" in html
        assert "Month 12" in html

    def test_subtitle_included_when_provided(self):
        html = _kpi_card("Runway", "Month 12", "Months before cash runs out")
        assert "Months before cash runs out" in html
        assert "kpi-subtitle" in html

    def test_no_subtitle_html_when_omitted(self):
        html = _kpi_card("LTV / CAC", "4.50x")
        assert "kpi-subtitle" not in html

    def test_html_escapes_label(self):
        html = _kpi_card("<b>Label</b>", "value")
        assert "<b>" not in html

    def test_html_escapes_value(self):
        html = _kpi_card("label", "<script>alert('x')</script>")
        assert "<script>" not in html

    def test_html_escapes_subtitle(self):
        html = _kpi_card("label", "value", "<img src=x>")
        assert "<img" not in html


class TestRenderHero:
    def test_renders_without_error(self):
        with patch("src.ui.components.st.markdown"):
            render_hero()

    def test_calls_markdown(self):
        with patch("src.ui.components.st.markdown") as mock_md:
            render_hero()
            mock_md.assert_called_once()


class TestRenderKeyMetrics:
    def _call(self, **overrides):
        defaults = dict(
            runway=12,
            funding_required=50_000.0,
            sustainable_break_even=8,
            ltv_to_cac=4.5,
            cac_payback=6.0,
            ending_cash=200_000.0,
        )
        col = _mock_col()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.columns", return_value=(col, col, col)),
        ):
            render_key_metrics(**{**defaults, **overrides})

    def test_renders_with_all_values(self):
        self._call()

    def test_renders_with_none_runway(self):
        self._call(runway=None)

    def test_renders_with_none_break_even(self):
        self._call(sustainable_break_even=None)

    def test_renders_with_none_ltv_cac(self):
        self._call(ltv_to_cac=None)

    def test_renders_with_none_cac_payback(self):
        self._call(cac_payback=None)

    def test_renders_with_zero_funding(self):
        self._call(funding_required=0.0)

    def test_renders_with_negative_ending_cash(self):
        self._call(ending_cash=-10_000.0)


class TestRenderStrategyInsights:
    def test_renders_with_insights(self):
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.markdown"),
        ):
            render_strategy_insights(["LTV/CAC is below target.", "Churn is elevated."])

    def test_renders_empty_list(self):
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.info") as mock_info,
        ):
            render_strategy_insights([])
            mock_info.assert_called_once()

    def test_one_markdown_call_per_insight(self):
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.markdown") as mock_md,
        ):
            render_strategy_insights(["A", "B", "C"])
            assert mock_md.call_count == 3


class TestRenderStrategyMemo:
    def test_renders_without_error(self):
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.caption"),
            patch("src.ui.components.st.markdown"),
        ):
            render_strategy_memo("MEMO\n\nContent here.")

    def test_escapes_html_in_memo(self):
        captured: list[str] = []

        def capture(content, **kwargs):
            captured.append(content)

        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.caption"),
            patch("src.ui.components.st.markdown", side_effect=capture),
        ):
            render_strategy_memo("<script>alert('xss')</script>")

        full = " ".join(captured)
        assert "<script>" not in full

    def test_caption_is_called(self):
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.caption") as mock_cap,
            patch("src.ui.components.st.markdown"),
        ):
            render_strategy_memo("memo text")
            mock_cap.assert_called_once()


class TestRenderForecastCharts:
    def test_renders_without_error(self):
        inputs = get_demo_business_inputs()
        forecast = generate_monthly_forecast(inputs)
        col = _mock_col()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.columns", return_value=(col, col)),
            patch("src.ui.components.st.plotly_chart"),
        ):
            render_forecast_charts(forecast)

    def test_four_charts_rendered(self):
        inputs = get_demo_business_inputs()
        forecast = generate_monthly_forecast(inputs)
        col = _mock_col()
        with (
            patch("src.ui.components.st.subheader"),
            patch("src.ui.components.st.columns", return_value=(col, col)),
            patch("src.ui.components.st.plotly_chart") as mock_chart,
        ):
            render_forecast_charts(forecast)
            assert mock_chart.call_count == 4


class TestRenderScenarioCharts:
    def test_renders_without_error(self):
        inputs = get_demo_business_inputs()
        comparison = compare_scenarios(inputs, get_demo_scenarios())
        col = _mock_col()
        with (
            patch("src.ui.components.st.columns", return_value=(col, col)),
            patch("src.ui.components.st.plotly_chart"),
        ):
            render_scenario_charts(comparison)

    def test_two_charts_rendered(self):
        inputs = get_demo_business_inputs()
        comparison = compare_scenarios(inputs, get_demo_scenarios())
        col = _mock_col()
        with (
            patch("src.ui.components.st.columns", return_value=(col, col)),
            patch("src.ui.components.st.plotly_chart") as mock_chart,
        ):
            render_scenario_charts(comparison)
            assert mock_chart.call_count == 2
