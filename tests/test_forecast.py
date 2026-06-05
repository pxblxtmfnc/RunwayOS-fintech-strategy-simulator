"""Unit tests for the monthly financial forecasting engine."""

import pandas as pd
import pytest

from src.data.demo import get_demo_business_inputs
from src.domain.models import BusinessInputs
from src.engine.forecast import FORECAST_COLUMNS, generate_monthly_forecast

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

_BASE = {
    "company_name": "Acme Corp",
    "starting_cash": 100_000.0,
    "starting_customers": 50,
    "monthly_arpu": 100.0,
    "monthly_churn": 0.05,
    "cac": 500.0,
    "monthly_marketing_spend": 10_000.0,
    "gross_margin": 0.70,
    "monthly_payroll": 50_000.0,
    "other_monthly_opex": 5_000.0,
    "projection_months": 12,
}


def _inputs(**overrides) -> BusinessInputs:
    return BusinessInputs(**{**_BASE, **overrides})


# ---------------------------------------------------------------------------
# Structure tests
# ---------------------------------------------------------------------------


def test_returns_dataframe():
    df = generate_monthly_forecast(_inputs())
    assert isinstance(df, pd.DataFrame)


def test_columns_exact_order():
    df = generate_monthly_forecast(_inputs())
    assert list(df.columns) == FORECAST_COLUMNS


def test_row_count_equals_projection_months():
    for months in (1, 6, 12, 24):
        df = generate_monthly_forecast(_inputs(projection_months=months))
        assert len(df) == months


def test_months_start_at_one_and_are_sequential():
    df = generate_monthly_forecast(_inputs(projection_months=6))
    assert list(df["month"]) == [1, 2, 3, 4, 5, 6]


# ---------------------------------------------------------------------------
# First-month calculation correctness
# ---------------------------------------------------------------------------


def test_first_month_calculations():
    """Hand-computed values for Acme Corp first month."""
    inputs = _inputs()
    df = generate_monthly_forecast(inputs)
    row = df.iloc[0]

    assert row["month"] == 1
    assert row["beginning_customers"] == pytest.approx(50.0)
    assert row["beginning_cash"] == pytest.approx(100_000.0)

    # new_customers = 10_000 / 500 = 20
    assert row["new_customers"] == pytest.approx(20.0)
    # churned_customers = 50 * 0.05 = 2.5
    assert row["churned_customers"] == pytest.approx(2.5)
    # ending_customers = max(0, 50 + 20 - 2.5) = 67.5
    assert row["ending_customers"] == pytest.approx(67.5)
    # average_customers = (50 + 67.5) / 2 = 58.75
    assert row["average_customers"] == pytest.approx(58.75)
    # revenue = 58.75 * 100 = 5875
    assert row["revenue"] == pytest.approx(5_875.0)
    # gross_profit = 5875 * 0.70 = 4112.5
    assert row["gross_profit"] == pytest.approx(4_112.5)
    # operating_result = 4112.5 - 10000 - 50000 - 5000 = -60887.5
    assert row["operating_result"] == pytest.approx(-60_887.5)
    # ending_cash = 100000 - 60887.5 = 39112.5
    assert row["ending_cash"] == pytest.approx(39_112.5)

    # Pass-through columns
    assert row["monthly_arpu"] == pytest.approx(100.0)
    assert row["gross_margin"] == pytest.approx(0.70)
    assert row["monthly_marketing_spend"] == pytest.approx(10_000.0)
    assert row["monthly_payroll"] == pytest.approx(50_000.0)
    assert row["other_monthly_opex"] == pytest.approx(5_000.0)


# ---------------------------------------------------------------------------
# State threading: month N+1 uses month N's ending values
# ---------------------------------------------------------------------------


def test_second_month_uses_first_month_ending_state():
    """Hand-computed values for Acme Corp second month."""
    df = generate_monthly_forecast(_inputs())
    m1 = df.iloc[0]
    m2 = df.iloc[1]

    # beginning state of month 2 must equal ending state of month 1
    assert m2["beginning_customers"] == pytest.approx(m1["ending_customers"])
    assert m2["beginning_cash"] == pytest.approx(m1["ending_cash"])

    # new_customers = 10_000 / 500 = 20 (constant)
    assert m2["new_customers"] == pytest.approx(20.0)
    # churned_customers = 67.5 * 0.05 = 3.375
    assert m2["churned_customers"] == pytest.approx(3.375)
    # ending_customers = max(0, 67.5 + 20 - 3.375) = 84.125
    assert m2["ending_customers"] == pytest.approx(84.125)
    # average_customers = (67.5 + 84.125) / 2 = 75.8125
    assert m2["average_customers"] == pytest.approx(75.8125)
    # revenue = 75.8125 * 100 = 7581.25
    assert m2["revenue"] == pytest.approx(7_581.25)
    # gross_profit = 7581.25 * 0.70 = 5306.875
    assert m2["gross_profit"] == pytest.approx(5_306.875)
    # operating_result = 5306.875 - 10000 - 50000 - 5000 = -59693.125
    assert m2["operating_result"] == pytest.approx(-59_693.125)
    # ending_cash = 39112.5 - 59693.125 = -20580.625
    assert m2["ending_cash"] == pytest.approx(-20_580.625)


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


def test_zero_marketing_spend_produces_zero_new_customers():
    df = generate_monthly_forecast(_inputs(monthly_marketing_spend=0.0))
    assert (df["new_customers"] == 0.0).all()


def test_zero_churn_produces_zero_churned_customers():
    df = generate_monthly_forecast(_inputs(monthly_churn=0.0))
    assert (df["churned_customers"] == 0.0).all()


def test_customers_never_become_negative():
    """High churn with no marketing spend drives customers toward zero, never below."""
    df = generate_monthly_forecast(
        _inputs(
            starting_customers=5,
            monthly_churn=1.0,
            monthly_marketing_spend=0.0,
            projection_months=6,
        )
    )
    assert (df["ending_customers"] >= 0.0).all()
    assert (df["beginning_customers"] >= 0.0).all()


def test_customers_floor_at_zero_not_below():
    """When churned > beginning + new, ending_customers must be exactly 0."""
    df = generate_monthly_forecast(
        _inputs(
            starting_customers=1,
            monthly_churn=1.0,
            monthly_marketing_spend=0.0,
            projection_months=3,
        )
    )
    # Month 1: beginning=1, churned=1, new=0, ending=max(0, 0)=0
    assert df.iloc[0]["ending_customers"] == pytest.approx(0.0)
    # Month 2 onward: all zeroes
    assert df.iloc[1]["ending_customers"] == pytest.approx(0.0)
    assert df.iloc[2]["ending_customers"] == pytest.approx(0.0)


def test_negative_cash_is_allowed_and_forecast_continues():
    """A company burning cash must still return all projected months."""
    inputs = _inputs(
        starting_cash=100.0,
        monthly_arpu=0.0,
        starting_customers=0,
        gross_margin=0.0,
        monthly_marketing_spend=0.0,
        monthly_payroll=500.0,
        other_monthly_opex=0.0,
        projection_months=3,
    )
    df = generate_monthly_forecast(inputs)

    assert len(df) == 3
    # Cash must go negative by month 1 (100 - 500 = -400)
    assert df.iloc[0]["ending_cash"] == pytest.approx(-400.0)
    assert df.iloc[1]["ending_cash"] == pytest.approx(-900.0)
    assert df.iloc[2]["ending_cash"] == pytest.approx(-1_400.0)
    # All rows are present despite negative cash
    assert (df["ending_cash"] < 0).all()


def test_profitable_company_increases_cash():
    """When gross_profit comfortably exceeds all opex, ending cash must grow."""
    inputs = _inputs(
        starting_customers=1_000,
        monthly_arpu=100.0,
        monthly_churn=0.0,
        cac=100.0,
        monthly_marketing_spend=1_000.0,
        gross_margin=0.80,
        monthly_payroll=0.0,
        other_monthly_opex=0.0,
        starting_cash=0.0,
        projection_months=3,
    )
    df = generate_monthly_forecast(inputs)
    # Each month's ending_cash must be greater than its beginning_cash
    assert (df["ending_cash"] > df["beginning_cash"]).all()


# ---------------------------------------------------------------------------
# Immutability and identity
# ---------------------------------------------------------------------------


def test_input_model_is_not_mutated():
    inputs = _inputs()
    original = inputs.model_dump()
    generate_monthly_forecast(inputs)
    assert inputs.model_dump() == original


def test_separate_calls_return_separate_dataframes():
    inputs = _inputs()
    df1 = generate_monthly_forecast(inputs)
    df2 = generate_monthly_forecast(inputs)
    assert df1 is not df2
    # Mutating one must not affect the other
    df1.iloc[0, 0] = 999
    assert df2.iloc[0]["month"] == 1


# ---------------------------------------------------------------------------
# NovaPay demo scenario
# ---------------------------------------------------------------------------


def test_novapay_demo_first_month():
    """Hand-computed expected values for the NovaPay Analytics demo scenario."""
    inputs = get_demo_business_inputs()
    df = generate_monthly_forecast(inputs)
    row = df.iloc[0]

    assert row["month"] == 1
    assert row["beginning_customers"] == pytest.approx(300.0)
    assert row["beginning_cash"] == pytest.approx(1_500_000.0)
    # new_customers = 90_000 / 3_000 = 30
    assert row["new_customers"] == pytest.approx(30.0)
    # churned_customers = 300 * 0.025 = 7.5
    assert row["churned_customers"] == pytest.approx(7.5)
    # ending_customers = max(0, 300 + 30 - 7.5) = 322.5
    assert row["ending_customers"] == pytest.approx(322.5)
    # average_customers = (300 + 322.5) / 2 = 311.25
    assert row["average_customers"] == pytest.approx(311.25)
    # revenue = 311.25 * 450 = 140_062.5
    assert row["revenue"] == pytest.approx(140_062.5)
    # gross_profit = 140_062.5 * 0.78 = 109_248.75
    assert row["gross_profit"] == pytest.approx(109_248.75)
    # operating_result = 109_248.75 - 90_000 - 130_000 - 35_000 = -145_751.25
    assert row["operating_result"] == pytest.approx(-145_751.25)
    # ending_cash = 1_500_000 - 145_751.25 = 1_354_248.75
    assert row["ending_cash"] == pytest.approx(1_354_248.75)


def test_novapay_demo_row_count():
    df = generate_monthly_forecast(get_demo_business_inputs())
    assert len(df) == 36
