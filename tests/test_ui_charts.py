"""Tests for src/ui/charts.py chart creation functions."""

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.ui.charts import (
    build_cumulative_performance_chart,
    cash_runway_chart,
    customer_growth_chart,
    revenue_and_operating_result_chart,
    scenario_ending_cash_chart,
    scenario_funding_required_chart,
)


@pytest.fixture()
def sample_forecast() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "month": [1, 2, 3],
            "ending_cash": [100_000.0, 90_000.0, 80_000.0],
            "revenue": [20_000.0, 21_000.0, 22_000.0],
            "operating_result": [-5_000.0, -4_000.0, -3_000.0],
            "ending_customers": [100, 105, 110],
        }
    )


@pytest.fixture()
def sample_comparison() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "scenario": ["Base", "Aggressive", "Conservative"],
            "ending_cash": [80_000.0, 120_000.0, 50_000.0],
            "funding_required": [0.0, 0.0, 30_000.0],
        }
    )


class TestCashRunwayChart:
    def test_returns_figure(self, sample_forecast):
        fig = cash_runway_chart(sample_forecast)
        assert isinstance(fig, go.Figure)

    def test_has_one_trace(self, sample_forecast):
        fig = cash_runway_chart(sample_forecast)
        assert len(fig.data) == 1

    def test_x_is_month(self, sample_forecast):
        fig = cash_runway_chart(sample_forecast)
        assert list(fig.data[0].x) == [1, 2, 3]

    def test_y_is_ending_cash(self, sample_forecast):
        fig = cash_runway_chart(sample_forecast)
        assert list(fig.data[0].y) == [100_000.0, 90_000.0, 80_000.0]


class TestRevenueAndOperatingResultChart:
    def test_returns_figure(self, sample_forecast):
        fig = revenue_and_operating_result_chart(sample_forecast)
        assert isinstance(fig, go.Figure)

    def test_has_two_traces(self, sample_forecast):
        fig = revenue_and_operating_result_chart(sample_forecast)
        assert len(fig.data) == 2

    def test_trace_names(self, sample_forecast):
        fig = revenue_and_operating_result_chart(sample_forecast)
        names = {t.name for t in fig.data}
        assert names == {"Revenue", "Operating Result"}


class TestCustomerGrowthChart:
    def test_returns_figure(self, sample_forecast):
        fig = customer_growth_chart(sample_forecast)
        assert isinstance(fig, go.Figure)

    def test_has_one_trace(self, sample_forecast):
        fig = customer_growth_chart(sample_forecast)
        assert len(fig.data) == 1

    def test_y_is_ending_customers(self, sample_forecast):
        fig = customer_growth_chart(sample_forecast)
        assert list(fig.data[0].y) == [100, 105, 110]


class TestBuildCumulativePerformanceChart:
    def test_returns_figure(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        assert isinstance(fig, go.Figure)

    def test_has_two_traces(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        assert len(fig.data) == 2

    def test_trace_names(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        names = {t.name for t in fig.data}
        assert names == {"Cumulative Revenue", "Cumulative Op. Result"}

    def test_cumulative_revenue_values(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        revenue_trace = next(t for t in fig.data if t.name == "Cumulative Revenue")
        assert list(revenue_trace.y) == [20_000.0, 41_000.0, 63_000.0]

    def test_cumulative_operating_result_values(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        op_trace = next(t for t in fig.data if t.name == "Cumulative Op. Result")
        assert list(op_trace.y) == [-5_000.0, -9_000.0, -12_000.0]

    def test_x_is_month(self, sample_forecast):
        fig = build_cumulative_performance_chart(sample_forecast)
        for trace in fig.data:
            assert list(trace.x) == [1, 2, 3]


class TestScenarioEndingCashChart:
    def test_returns_figure(self, sample_comparison):
        fig = scenario_ending_cash_chart(sample_comparison)
        assert isinstance(fig, go.Figure)

    def test_has_one_bar_trace(self, sample_comparison):
        fig = scenario_ending_cash_chart(sample_comparison)
        assert len(fig.data) == 1
        assert isinstance(fig.data[0], go.Bar)

    def test_x_is_scenario_names(self, sample_comparison):
        fig = scenario_ending_cash_chart(sample_comparison)
        assert list(fig.data[0].x) == ["Base", "Aggressive", "Conservative"]


class TestScenarioFundingRequiredChart:
    def test_returns_figure(self, sample_comparison):
        fig = scenario_funding_required_chart(sample_comparison)
        assert isinstance(fig, go.Figure)

    def test_has_one_bar_trace(self, sample_comparison):
        fig = scenario_funding_required_chart(sample_comparison)
        assert len(fig.data) == 1
        assert isinstance(fig.data[0], go.Bar)

    def test_y_is_funding_required(self, sample_comparison):
        fig = scenario_funding_required_chart(sample_comparison)
        assert list(fig.data[0].y) == [0.0, 0.0, 30_000.0]
