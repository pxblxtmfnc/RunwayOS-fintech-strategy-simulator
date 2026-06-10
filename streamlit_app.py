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
    render_custom_scenario_controls,
    render_forecast_charts,
    render_forecast_table,
    render_hero,
    render_key_metrics,
    render_scenario_charts,
    render_scenario_comparison,
    render_sidebar,
    render_strategy_insights,
    render_strategy_memo,
)

st.set_page_config(
    page_title="RunwayOS — Fintech Strategy Simulator",
    page_icon="📊",
    layout="wide",
)

st.markdown(
    """
<style>
.kpi-card {
    background: #f8f9fc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 20px 16px;
    text-align: center;
}
.kpi-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748b;
    margin-bottom: 8px;
}
.kpi-value {
    font-size: 22px;
    font-weight: 700;
    color: #1e293b;
}
.kpi-subtitle {
    font-size: 11px;
    color: #94a3b8;
    margin-top: 6px;
    line-height: 1.4;
}
.hero-title {
    font-size: 34px;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 4px;
}
.hero-subtitle {
    font-size: 17px;
    font-weight: 500;
    color: #475569;
    margin-bottom: 6px;
}
.hero-tagline {
    font-size: 14px;
    color: #94a3b8;
    margin-bottom: 0;
}
.memo-block {
    background: #f8f9fc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #2563eb;
    border-radius: 8px;
    padding: 24px 28px;
    font-family: "Courier New", Courier, monospace;
    font-size: 13px;
    white-space: pre-wrap;
    line-height: 1.7;
    color: #1e293b;
}
</style>
""",
    unsafe_allow_html=True,
)

defaults = get_demo_business_inputs()
inputs = render_sidebar(defaults)
if inputs is None:
    st.stop()

forecast = generate_monthly_forecast(inputs)

runway = calculate_runway(forecast)
funding_required = calculate_funding_required(forecast)
sustainable_be = calculate_sustainable_break_even(forecast)
ltv_to_cac = calculate_ltv_to_cac(inputs)
cac_payback = calculate_cac_payback_period(inputs)
ending_cash = float(forecast["ending_cash"].iloc[-1])

render_hero()

st.divider()

tab_overview, tab_forecast, tab_scenarios, tab_memo = st.tabs(
    ["Overview", "Forecast", "Scenarios", "Strategy Memo"]
)

# Render custom scenario controls first so their state is available before
# the comparison is computed (Streamlit evaluates all tab blocks in order).
with tab_scenarios:
    st.caption(
        "Compare how different strategic choices affect runway, "
        "funding needs, and cash position."
    )
    custom_scenario = render_custom_scenario_controls(inputs)

scenarios = get_demo_scenarios()
if custom_scenario is not None:
    scenarios = scenarios + [custom_scenario]

comparison = compare_scenarios(inputs, scenarios)
insights = generate_strategy_insights(comparison)
memo = generate_strategy_memo(inputs.company_name, comparison, insights)

with tab_overview:
    st.caption(
        "High-level financial health metrics and strategic signals "
        "based on your current inputs."
    )
    render_key_metrics(
        runway=runway,
        funding_required=funding_required,
        sustainable_break_even=sustainable_be,
        ltv_to_cac=ltv_to_cac,
        cac_payback=cac_payback,
        ending_cash=ending_cash,
    )
    st.markdown("---")
    render_strategy_insights(insights)

with tab_forecast:
    st.caption(
        f"Monthly simulation across your "
        f"{inputs.projection_months}-month forecast horizon."
    )
    render_forecast_charts(forecast)
    st.markdown("---")
    render_forecast_table(forecast)

with tab_scenarios:
    render_scenario_comparison(comparison)
    st.markdown("---")
    render_scenario_charts(comparison)

with tab_memo:
    render_strategy_memo(memo)
