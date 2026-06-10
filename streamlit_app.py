"""Streamlit entry point for RunwayOS — Fintech Strategy Simulator."""

import streamlit as st

from src.data.demo import get_demo_business_inputs
from src.engine.forecast import generate_monthly_forecast
from src.engine.metrics import (
    calculate_cac_payback_period,
    calculate_funding_required,
    calculate_ltv_to_cac,
    calculate_runway,
    calculate_sustainable_break_even,
)
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.strategy.memo import generate_strategy_memo
from src.strategy.rules import generate_strategy_insights
from src.ui.components import (
    render_company_overview,
    render_forecast_table,
    render_key_metrics,
    render_scenario_comparison,
    render_strategy_insights,
    render_strategy_memo,
)

st.set_page_config(
    page_title="RunwayOS — Fintech Strategy Simulator",
    layout="wide",
)

st.title("RunwayOS — Fintech Strategy Simulator")

inputs = get_demo_business_inputs()
forecast = generate_monthly_forecast(inputs)
scenarios = get_demo_scenarios()
comparison = compare_scenarios(inputs, scenarios)
insights = generate_strategy_insights(comparison)
memo = generate_strategy_memo(inputs.company_name, comparison, insights)

runway = calculate_runway(forecast)
funding_required = calculate_funding_required(forecast)
sustainable_be = calculate_sustainable_break_even(forecast)
ltv_to_cac = calculate_ltv_to_cac(inputs)
cac_payback = calculate_cac_payback_period(inputs)
ending_cash = float(forecast["ending_cash"].iloc[-1])

st.divider()

render_company_overview(
    company_name=inputs.company_name,
    starting_cash=inputs.starting_cash,
    starting_customers=inputs.starting_customers,
    projection_months=inputs.projection_months,
)

st.divider()

render_key_metrics(
    runway=runway,
    funding_required=funding_required,
    sustainable_break_even=sustainable_be,
    ltv_to_cac=ltv_to_cac,
    cac_payback=cac_payback,
    ending_cash=ending_cash,
)

st.divider()

render_forecast_table(forecast)

st.divider()

render_scenario_comparison(comparison)

st.divider()

render_strategy_insights(insights)

st.divider()

render_strategy_memo(memo)
