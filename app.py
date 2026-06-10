"""Terminal entry point for RunwayOS — Fintech Strategy Simulator."""

from src.data.demo import get_demo_business_inputs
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

_DIVIDER = "=" * 60


def _fmt_currency(value: float) -> str:
    """Format a currency value; negative values render as -$X,XXX.XX."""
    if value < 0:
        return f"-${abs(value):,.2f}"
    return f"${value:,.2f}"


def _fmt_optional_currency(value: float | None) -> str:
    """Return formatted currency or 'N/A' for None."""
    if value is None:
        return "N/A"
    return _fmt_currency(value)


def _fmt_month_or(value: int | None, fallback: str) -> str:
    """Return 'Month N' for an integer month, or fallback for None."""
    if value is None:
        return fallback
    return f"Month {value}"


def _fmt_float_or_na(value: float | None, unit: str = "") -> str:
    """Return a formatted float with optional unit suffix, or 'N/A' for None."""
    if value is None:
        return "N/A"
    return f"{value:,.2f}{unit}"


def main() -> None:
    """Load NovaPay demo data, generate forecast, and print terminal summary."""
    inputs = get_demo_business_inputs()
    forecast = generate_monthly_forecast(inputs)

    mrr = calculate_mrr(forecast)
    arr = calculate_arr(forecast)
    burn_rate = calculate_burn_rate(forecast)
    runway = calculate_runway(forecast)
    customer_lifetime = calculate_customer_lifetime(inputs)
    ltv = calculate_ltv(inputs)
    ltv_to_cac = calculate_ltv_to_cac(inputs)
    cac_payback = calculate_cac_payback_period(inputs)
    sustainable_be = calculate_sustainable_break_even(forecast)
    funding_required = calculate_funding_required(forecast)
    cumulative_revenue = calculate_cumulative_revenue(forecast)
    cumulative_op_result = calculate_cumulative_operating_result(forecast)

    m1 = forecast.iloc[0]
    final = forecast.iloc[-1]

    print(_DIVIDER)
    print("RunwayOS — Fintech Strategy Simulator")
    print(_DIVIDER)
    print()
    print(f"Company:               {inputs.company_name}")
    print(f"Forecast horizon:      {inputs.projection_months} months")
    print(f"Starting cash:         {_fmt_currency(inputs.starting_cash)}")
    print(f"Starting customers:    {inputs.starting_customers}")
    print()
    print("--- Month 1 ---")
    print(f"Revenue:               {_fmt_currency(m1['revenue'])}")
    print(f"Operating result:      {_fmt_currency(m1['operating_result'])}")
    print(f"Ending cash:           {_fmt_currency(m1['ending_cash'])}")
    print()
    print(f"--- Month {int(final['month'])} (Final) ---")
    print(f"Customers:             {final['ending_customers']:,.1f}")
    print(f"Revenue:               {_fmt_currency(final['revenue'])}")
    print(f"Ending cash:           {_fmt_currency(final['ending_cash'])}")
    print()
    print("--- Month 1 Metrics ---")
    print(f"MRR:                   {_fmt_currency(mrr.iloc[0])}")
    print(f"ARR:                   {_fmt_currency(arr.iloc[0])}")
    print(f"Burn rate:             {_fmt_currency(burn_rate.iloc[0])}")
    print()
    print("--- Unit Economics ---")
    print(f"Customer lifetime:     {_fmt_float_or_na(customer_lifetime, ' months')}")
    print(f"LTV:                   {_fmt_optional_currency(ltv)}")
    print(f"LTV/CAC:               {_fmt_float_or_na(ltv_to_cac)}")
    print(f"CAC payback:           {_fmt_float_or_na(cac_payback, ' months')}")
    print()
    print("--- Financial Health ---")
    print(f"Runway:                {_fmt_month_or(runway, 'Exceeds forecast horizon')}")
    print(f"Sustainable break-even: {_fmt_month_or(sustainable_be, 'Not reached')}")
    print(f"Funding required:      {_fmt_currency(funding_required)}")
    print()
    print("--- Cumulative (Full Horizon) ---")
    final_cum_rev = _fmt_currency(cumulative_revenue.iloc[-1])
    final_cum_op = _fmt_currency(cumulative_op_result.iloc[-1])
    print(f"Cumulative revenue:          {final_cum_rev}")
    print(f"Cumulative operating result: {final_cum_op}")
    print()
    print(_DIVIDER)


if __name__ == "__main__":
    main()
