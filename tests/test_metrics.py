"""Unit tests for the core financial metric functions."""

import pandas as pd
import pytest

from src.data.demo import get_demo_business_inputs
from src.domain.models import BusinessInputs
from src.engine.forecast import generate_monthly_forecast
from src.engine.metrics import (
    calculate_arr,
    calculate_burn_rate,
    calculate_cac_payback_period,
    calculate_cumulative_operating_result,
    calculate_cumulative_revenue,
    calculate_customer_lifetime,
    calculate_funding_required,
    calculate_ltv,
    calculate_ltv_to_cac,
    calculate_mrr,
    calculate_runway,
    calculate_sustainable_break_even,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

_BASE_INPUTS = {
    "company_name": "Test Corp",
    "starting_cash": 200_000.0,
    "starting_customers": 100,
    "monthly_arpu": 100.0,
    "monthly_churn": 0.05,
    "cac": 500.0,
    "monthly_marketing_spend": 10_000.0,
    "gross_margin": 0.80,
    "monthly_payroll": 50_000.0,
    "other_monthly_opex": 5_000.0,
    "projection_months": 12,
}


def _inputs(**overrides) -> BusinessInputs:
    return BusinessInputs(**{**_BASE_INPUTS, **overrides})


def _df(**columns) -> pd.DataFrame:
    """Build a minimal DataFrame from keyword-argument column arrays."""
    return pd.DataFrame(columns)


# ---------------------------------------------------------------------------
# MRR
# ---------------------------------------------------------------------------


def test_mrr_basic_calculation():
    df = _df(ending_customers=[100.0, 110.0, 120.0], monthly_arpu=[50.0, 50.0, 50.0])
    result = calculate_mrr(df)
    expected = pd.Series([5_000.0, 5_500.0, 6_000.0], name="mrr")
    pd.testing.assert_series_equal(result, expected)


def test_mrr_series_name():
    df = _df(ending_customers=[100.0], monthly_arpu=[50.0])
    assert calculate_mrr(df).name == "mrr"


def test_mrr_uses_ending_customers_not_average():
    df = _df(ending_customers=[200.0], monthly_arpu=[10.0])
    assert calculate_mrr(df).iloc[0] == pytest.approx(2_000.0)


# ---------------------------------------------------------------------------
# ARR
# ---------------------------------------------------------------------------


def test_arr_equals_mrr_times_twelve():
    df = _df(ending_customers=[100.0, 200.0], monthly_arpu=[50.0, 50.0])
    mrr = calculate_mrr(df)
    arr = calculate_arr(df)
    pd.testing.assert_series_equal(arr, (mrr * 12).rename("arr"))


def test_arr_series_name():
    df = _df(ending_customers=[100.0], monthly_arpu=[50.0])
    assert calculate_arr(df).name == "arr"


# ---------------------------------------------------------------------------
# Burn rate
# ---------------------------------------------------------------------------


def test_burn_rate_losing_month():
    df = _df(operating_result=[-10_000.0])
    assert calculate_burn_rate(df).iloc[0] == pytest.approx(10_000.0)


def test_burn_rate_break_even_month():
    df = _df(operating_result=[0.0])
    assert calculate_burn_rate(df).iloc[0] == pytest.approx(0.0)


def test_burn_rate_profitable_month():
    df = _df(operating_result=[5_000.0])
    assert calculate_burn_rate(df).iloc[0] == pytest.approx(0.0)


def test_burn_rate_mixed_months():
    df = _df(operating_result=[-20_000.0, 0.0, 8_000.0, -3_500.0])
    expected = pd.Series([20_000.0, 0.0, 0.0, 3_500.0], name="burn_rate")
    pd.testing.assert_series_equal(calculate_burn_rate(df), expected)


def test_burn_rate_series_name():
    df = _df(operating_result=[0.0])
    assert calculate_burn_rate(df).name == "burn_rate"


# ---------------------------------------------------------------------------
# Runway
# ---------------------------------------------------------------------------


def test_runway_when_cash_goes_negative():
    df = _df(
        month=[1, 2, 3, 4, 5],
        ending_cash=[50_000.0, 30_000.0, -5_000.0, -20_000.0, -40_000.0],
    )
    assert calculate_runway(df) == 3


def test_runway_when_cash_exactly_zero():
    df = _df(
        month=[1, 2, 3],
        ending_cash=[10_000.0, 0.0, -5_000.0],
    )
    assert calculate_runway(df) == 2


def test_runway_returns_none_when_cash_stays_positive():
    df = _df(
        month=[1, 2, 3, 4],
        ending_cash=[10_000.0, 8_000.0, 6_000.0, 4_000.0],
    )
    assert calculate_runway(df) is None


def test_runway_returns_first_negative_month_not_deepest():
    df = _df(
        month=[1, 2, 3, 4],
        ending_cash=[5_000.0, -1_000.0, -100_000.0, -200_000.0],
    )
    assert calculate_runway(df) == 2


# ---------------------------------------------------------------------------
# Customer lifetime
# ---------------------------------------------------------------------------


def test_customer_lifetime_with_positive_churn():
    inputs = _inputs(monthly_churn=0.05)
    assert calculate_customer_lifetime(inputs) == pytest.approx(20.0)


def test_customer_lifetime_with_low_churn():
    inputs = _inputs(monthly_churn=0.025)
    assert calculate_customer_lifetime(inputs) == pytest.approx(40.0)


def test_customer_lifetime_returns_none_with_zero_churn():
    inputs = _inputs(monthly_churn=0.0)
    assert calculate_customer_lifetime(inputs) is None


# ---------------------------------------------------------------------------
# LTV
# ---------------------------------------------------------------------------


def test_ltv_calculation():
    # LTV = arpu * gross_margin * (1 / churn) = 100 * 0.8 * 20 = 1_600
    inputs = _inputs(monthly_arpu=100.0, gross_margin=0.80, monthly_churn=0.05)
    assert calculate_ltv(inputs) == pytest.approx(1_600.0)


def test_ltv_returns_none_with_zero_churn():
    inputs = _inputs(monthly_churn=0.0)
    assert calculate_ltv(inputs) is None


# ---------------------------------------------------------------------------
# LTV / CAC
# ---------------------------------------------------------------------------


def test_ltv_to_cac_calculation():
    # LTV = 100 * 0.8 * 20 = 1_600; CAC = 500; ratio = 3.2
    inputs = _inputs(
        monthly_arpu=100.0, gross_margin=0.80, monthly_churn=0.05, cac=500.0
    )
    assert calculate_ltv_to_cac(inputs) == pytest.approx(3.2)


def test_ltv_to_cac_returns_none_with_zero_churn():
    inputs = _inputs(monthly_churn=0.0)
    assert calculate_ltv_to_cac(inputs) is None


# ---------------------------------------------------------------------------
# CAC payback period
# ---------------------------------------------------------------------------


def test_cac_payback_period_calculation():
    # payback = cac / (arpu * gross_margin) = 1_000 / (100 * 0.5) = 20
    inputs = _inputs(cac=1_000.0, monthly_arpu=100.0, gross_margin=0.50)
    assert calculate_cac_payback_period(inputs) == pytest.approx(20.0)


def test_cac_payback_period_returns_none_when_arpu_zero():
    inputs = _inputs(monthly_arpu=0.0)
    assert calculate_cac_payback_period(inputs) is None


def test_cac_payback_period_returns_none_when_gross_margin_zero():
    inputs = _inputs(gross_margin=0.0)
    assert calculate_cac_payback_period(inputs) is None


# ---------------------------------------------------------------------------
# Sustainable break-even
# ---------------------------------------------------------------------------


def test_sustainable_break_even_three_consecutive_from_month_one():
    df = _df(month=[1, 2, 3], operating_result=[1_000.0, 2_000.0, 3_000.0])
    assert calculate_sustainable_break_even(df) == 1


def test_sustainable_break_even_returns_first_month_of_qualifying_sequence():
    df = _df(
        month=[1, 2, 3, 4, 5, 6, 7],
        operating_result=[-500.0, -100.0, -50.0, -10.0, 100.0, 200.0, 300.0],
    )
    assert calculate_sustainable_break_even(df) == 5


def test_sustainable_break_even_sequence_interrupted_then_resumes():
    # Months 2–3 positive, month 4 negative, months 5–7 positive: run of 3 starts at 5
    df = _df(
        month=[1, 2, 3, 4, 5, 6, 7],
        operating_result=[-100.0, 50.0, 60.0, -10.0, 70.0, 80.0, 90.0],
    )
    assert calculate_sustainable_break_even(df) == 5


def test_sustainable_break_even_returns_none_when_only_two_consecutive():
    df = _df(
        month=[1, 2, 3, 4],
        operating_result=[-100.0, 100.0, 200.0, -50.0],
    )
    assert calculate_sustainable_break_even(df) is None


def test_sustainable_break_even_returns_none_when_only_one_consecutive():
    df = _df(
        month=[1, 2, 3],
        operating_result=[100.0, -200.0, 300.0],
    )
    assert calculate_sustainable_break_even(df) is None


def test_sustainable_break_even_returns_none_when_never_profitable():
    df = _df(
        month=[1, 2, 3, 4, 5],
        operating_result=[-100.0, -200.0, -300.0, -400.0, -500.0],
    )
    assert calculate_sustainable_break_even(df) is None


def test_sustainable_break_even_zero_not_counted_as_positive():
    df = _df(month=[1, 2, 3], operating_result=[0.0, 0.0, 0.0])
    assert calculate_sustainable_break_even(df) is None


# ---------------------------------------------------------------------------
# Funding required
# ---------------------------------------------------------------------------


def test_funding_required_when_cash_goes_negative():
    df = _df(ending_cash=[10_000.0, 5_000.0, -8_000.0, -12_000.0])
    assert calculate_funding_required(df) == pytest.approx(12_000.0)


def test_funding_required_returns_zero_when_cash_positive():
    df = _df(ending_cash=[10_000.0, 8_000.0, 6_000.0])
    assert calculate_funding_required(df) == 0.0


def test_funding_required_returns_zero_not_none():
    df = _df(ending_cash=[5_000.0])
    result = calculate_funding_required(df)
    assert result == 0.0
    assert isinstance(result, float)


# ---------------------------------------------------------------------------
# Cumulative revenue
# ---------------------------------------------------------------------------


def test_cumulative_revenue_running_total():
    df = _df(revenue=[100.0, 200.0, 300.0])
    result = calculate_cumulative_revenue(df)
    expected = pd.Series([100.0, 300.0, 600.0], name="cumulative_revenue")
    pd.testing.assert_series_equal(result, expected)


def test_cumulative_revenue_series_name():
    df = _df(revenue=[100.0])
    assert calculate_cumulative_revenue(df).name == "cumulative_revenue"


# ---------------------------------------------------------------------------
# Cumulative operating result
# ---------------------------------------------------------------------------


def test_cumulative_operating_result_running_total():
    df = _df(operating_result=[-100.0, 50.0, 75.0])
    result = calculate_cumulative_operating_result(df)
    expected = pd.Series([-100.0, -50.0, 25.0], name="cumulative_operating_result")
    pd.testing.assert_series_equal(result, expected)


def test_cumulative_operating_result_series_name():
    df = _df(operating_result=[0.0])
    result = calculate_cumulative_operating_result(df)
    assert result.name == "cumulative_operating_result"


# ---------------------------------------------------------------------------
# Missing column validation
# ---------------------------------------------------------------------------


def test_mrr_raises_for_missing_monthly_arpu():
    df = _df(ending_customers=[100.0])
    with pytest.raises(ValueError, match="monthly_arpu"):
        calculate_mrr(df)


def test_arr_raises_for_missing_ending_customers():
    df = _df(monthly_arpu=[50.0])
    with pytest.raises(ValueError, match="ending_customers"):
        calculate_arr(df)


def test_burn_rate_raises_for_missing_operating_result():
    with pytest.raises(ValueError, match="operating_result"):
        calculate_burn_rate(_df(other=[1.0]))


def test_runway_raises_for_missing_ending_cash():
    df = _df(month=[1])
    with pytest.raises(ValueError, match="ending_cash"):
        calculate_runway(df)


def test_runway_raises_for_missing_month():
    df = _df(ending_cash=[1_000.0])
    with pytest.raises(ValueError, match="month"):
        calculate_runway(df)


def test_sustainable_break_even_raises_for_missing_operating_result():
    df = _df(month=[1])
    with pytest.raises(ValueError, match="operating_result"):
        calculate_sustainable_break_even(df)


def test_funding_required_raises_for_missing_ending_cash():
    with pytest.raises(ValueError, match="ending_cash"):
        calculate_funding_required(_df(other=[1.0]))


def test_cumulative_revenue_raises_for_missing_revenue():
    with pytest.raises(ValueError, match="revenue"):
        calculate_cumulative_revenue(_df(other=[1.0]))


def test_cumulative_operating_result_raises_for_missing_operating_result():
    with pytest.raises(ValueError, match="operating_result"):
        calculate_cumulative_operating_result(_df(other=[1.0]))


# ---------------------------------------------------------------------------
# Immutability
# ---------------------------------------------------------------------------


def test_metric_functions_do_not_mutate_forecast():
    inputs = _inputs()
    forecast = generate_monthly_forecast(inputs)
    original = forecast.copy()

    calculate_mrr(forecast)
    calculate_arr(forecast)
    calculate_burn_rate(forecast)
    calculate_runway(forecast)
    calculate_sustainable_break_even(forecast)
    calculate_funding_required(forecast)
    calculate_cumulative_revenue(forecast)
    calculate_cumulative_operating_result(forecast)

    pd.testing.assert_frame_equal(forecast, original)


# ---------------------------------------------------------------------------
# NovaPay demo integration
# ---------------------------------------------------------------------------


def test_novapay_customer_lifetime():
    # 1 / 0.025 = 40 months
    inputs = get_demo_business_inputs()
    assert calculate_customer_lifetime(inputs) == pytest.approx(40.0)


def test_novapay_ltv():
    # 450 * 0.78 * 40 = 14_040
    assert calculate_ltv(get_demo_business_inputs()) == pytest.approx(14_040.0)


def test_novapay_ltv_to_cac():
    # 14_040 / 3_000 = 4.68
    assert calculate_ltv_to_cac(get_demo_business_inputs()) == pytest.approx(4.68)


def test_novapay_cac_payback_period():
    # 3_000 / (450 * 0.78) = 3_000 / 351
    assert calculate_cac_payback_period(get_demo_business_inputs()) == pytest.approx(
        3_000.0 / 351.0
    )


def test_novapay_month_one_mrr():
    # From test_forecast.py: ending_customers month 1 = 322.5; arpu = 450
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    mrr = calculate_mrr(forecast)
    assert mrr.iloc[0] == pytest.approx(145_125.0)  # 322.5 * 450
    assert mrr.name == "mrr"


def test_novapay_month_one_arr():
    # ARR = MRR * 12 = 145_125 * 12 = 1_741_500
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    arr = calculate_arr(forecast)
    assert arr.iloc[0] == pytest.approx(1_741_500.0)
    assert arr.name == "arr"


def test_novapay_month_one_burn_rate():
    # From test_forecast.py: operating_result month 1 = -145_751.25
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    burn = calculate_burn_rate(forecast)
    assert burn.iloc[0] == pytest.approx(145_751.25)
    assert burn.name == "burn_rate"


def test_novapay_requires_funding():
    # NovaPay burns through its starting cash before reaching sustained profitability
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    assert calculate_funding_required(forecast) > 0.0


def test_novapay_runway_is_not_none():
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    runway = calculate_runway(forecast)
    assert runway is not None


def test_novapay_runway_matches_first_negative_cash_row():
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    runway = calculate_runway(forecast)
    first_broke = int(forecast.loc[forecast["ending_cash"] <= 0, "month"].iloc[0])
    assert runway == first_broke


def test_novapay_cumulative_revenue_is_nondecreasing():
    # All monthly revenues are non-negative, so the cumulative must never decrease
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    cum_rev = calculate_cumulative_revenue(forecast)
    assert (cum_rev.diff().fillna(cum_rev.iloc[0]) >= 0).all()
    assert cum_rev.name == "cumulative_revenue"


def test_novapay_cumulative_operating_result_series_name():
    forecast = generate_monthly_forecast(get_demo_business_inputs())
    result = calculate_cumulative_operating_result(forecast)
    assert result.name == "cumulative_operating_result"
    assert len(result) == 36
