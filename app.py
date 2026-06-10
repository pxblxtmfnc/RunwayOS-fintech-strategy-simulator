"""Terminal entry point for RunwayOS — Fintech Strategy Simulator."""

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
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.strategy.memo import generate_strategy_memo
from src.strategy.rules import generate_strategy_insights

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


def _fmt_ratio(value: float | None) -> str:
    """Return a ratio formatted as '4.68x', or 'N/A' for None."""
    if value is None:
        return "N/A"
    return f"{value:.2f}x"


def _nan_to_none(value: object) -> float | None:
    """Return None if value is None or NaN (pandas float columns store None as NaN)."""
    if value is None:
        return None
    try:
        f = float(value)  # type: ignore[arg-type]
        return None if f != f else f  # NaN != NaN
    except (TypeError, ValueError):
        return None


def _int_or_none(value: object) -> int | None:
    """Return int if value is a finite number, else None (handles pandas NaN)."""
    if value is None:
        return None
    try:
        f = float(value)  # type: ignore[arg-type]
        return None if f != f else int(f)  # NaN != NaN
    except (TypeError, ValueError):
        return None


def _print_scenario_comparison(inputs: BusinessInputs) -> None:
    """Print the built-in scenario comparison table to the terminal."""
    scenarios = get_demo_scenarios()
    comparison = compare_scenarios(inputs, scenarios)

    print(_DIVIDER)
    print("Scenario Comparison")
    print(_DIVIDER)

    for _, row in comparison.iterrows():
        runway = _fmt_month_or(_int_or_none(row["runway_month"]), "Exceeds horizon")
        be = _fmt_month_or(
            _int_or_none(row["sustainable_break_even_month"]), "Not reached"
        )
        funding = _fmt_currency(float(row["funding_required"]))
        cash = _fmt_currency(float(row["ending_cash"]))
        customers = f"{float(row['ending_customers']):,.0f}"
        cum_rev = _fmt_currency(float(row["cumulative_revenue"]))
        ltv_cac = _fmt_ratio(_nan_to_none(row["ltv_to_cac"]))
        payback = _fmt_float_or_na(_nan_to_none(row["cac_payback_period"]), " months")

        print()
        print(f"  {row['scenario']}")
        print(f"  Description:            {row['description']}")
        print(f"  Runway:                 {runway}")
        print(f"  Sustainable break-even: {be}")
        print(f"  Funding required:       {funding}")
        print(f"  Ending cash:            {cash}")
        print(f"  Ending customers:       {customers}")
        print(f"  Cumulative revenue:     {cum_rev}")
        print(f"  LTV/CAC:                {ltv_cac}")
        print(f"  CAC payback:            {payback}")
        print()

    print(_DIVIDER)


def _print_strategy_insights(inputs: BusinessInputs) -> None:
    """Print rule-based strategic insights derived from the scenario comparison."""
    scenarios = get_demo_scenarios()
    comparison = compare_scenarios(inputs, scenarios)
    insights = generate_strategy_insights(comparison)

    print(_DIVIDER)
    print("Strategic Insights")
    print(_DIVIDER)
    print()
    for i, insight in enumerate(insights, start=1):
        print(f"  {i}. {insight}")
    print()
    print(_DIVIDER)
    print()


def _print_strategy_memo(inputs: BusinessInputs) -> None:
    """Print the strategy memo derived from scenario comparison and insights."""
    scenarios = get_demo_scenarios()
    comparison = compare_scenarios(inputs, scenarios)
    insights = generate_strategy_insights(comparison)
    memo = generate_strategy_memo(inputs.company_name, comparison, insights)

    print(_DIVIDER)
    print("Strategy Memo")
    print(_DIVIDER)
    print()
    print(memo)
    print(_DIVIDER)
    print()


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
    print(f"LTV/CAC:               {_fmt_ratio(ltv_to_cac)}")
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
    print()

    _print_scenario_comparison(inputs)
    _print_strategy_insights(inputs)
    _print_strategy_memo(inputs)


if __name__ == "__main__":
    main()
