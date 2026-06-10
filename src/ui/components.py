"""Streamlit UI components for RunwayOS."""

import html

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from src.domain.models import BusinessInputs
from src.engine.scenarios import Scenario, ScenarioAdjustments
from src.ui.charts import (
    build_cumulative_performance_chart,
    cash_runway_chart,
    customer_growth_chart,
    revenue_and_operating_result_chart,
    scenario_ending_cash_chart,
    scenario_funding_required_chart,
)
from src.ui.formatting import (
    dataframe_to_csv_bytes,
    fmt_currency,
    fmt_float_or_na,
    fmt_month_or,
    fmt_ratio,
    int_or_none,
    nan_to_none,
)


def build_business_inputs(
    company_name: str,
    starting_cash: float,
    starting_customers: int,
    monthly_arpu: float,
    churn_pct: float,
    cac: float,
    monthly_marketing_spend: float,
    gross_margin_pct: float,
    monthly_payroll: float,
    other_monthly_opex: float,
    projection_months: int,
) -> BusinessInputs:
    """Build a validated BusinessInputs from sidebar values.

    churn_pct and gross_margin_pct are expressed as percentages (0–100)
    and are converted to fractions (0–1) before validation.
    """
    return BusinessInputs(
        company_name=company_name,
        starting_cash=starting_cash,
        starting_customers=starting_customers,
        monthly_arpu=monthly_arpu,
        monthly_churn=churn_pct / 100.0,
        cac=cac,
        monthly_marketing_spend=monthly_marketing_spend,
        gross_margin=gross_margin_pct / 100.0,
        monthly_payroll=monthly_payroll,
        other_monthly_opex=other_monthly_opex,
        projection_months=projection_months,
    )


def render_sidebar(defaults: BusinessInputs) -> BusinessInputs | None:
    """Render sidebar with editable business inputs.

    Returns a validated BusinessInputs built from widget values,
    or None (after showing st.error) if validation fails.
    """
    with st.sidebar:
        st.markdown("## RunwayOS")
        st.markdown("*Fintech Strategy Simulator*")
        st.divider()

        st.markdown("**Company Profile**")
        company_name = st.text_input("Company Name", value=defaults.company_name)
        projection_months = st.number_input(
            "Projection Months",
            min_value=1,
            max_value=120,
            value=defaults.projection_months,
            step=1,
            help="Number of months to simulate (1–120).",
        )

        st.markdown("**Starting Position**")
        starting_cash = st.number_input(
            "Starting Cash ($)",
            min_value=0.0,
            value=defaults.starting_cash,
            step=10_000.0,
            format="%.2f",
            help="Initial cash balance at the start of the forecast.",
        )
        starting_customers = st.number_input(
            "Starting Customers",
            min_value=0,
            value=defaults.starting_customers,
            step=10,
            help="Number of active subscribers at month 0.",
        )

        st.markdown("**Growth Assumptions**")
        monthly_marketing_spend = st.number_input(
            "Monthly Marketing Spend ($)",
            min_value=0.0,
            value=defaults.monthly_marketing_spend,
            step=1_000.0,
            format="%.2f",
            help=(
                "Marketing budget; divided by CAC to determine new customers"
                " acquired each month."
            ),
        )
        cac = st.number_input(
            "CAC ($)",
            min_value=0.01,
            value=defaults.cac,
            step=100.0,
            format="%.2f",
            help="Fully-loaded cost to acquire one new subscriber.",
        )
        churn_pct = st.number_input(
            "Monthly Churn (%)",
            min_value=0.0,
            max_value=100.0,
            value=round(defaults.monthly_churn * 100, 4),
            step=0.1,
            format="%.1f",
            help="Percentage of subscribers who cancel each month.",
        )

        st.markdown("**Revenue Economics**")
        monthly_arpu = st.number_input(
            "Monthly ARPU ($)",
            min_value=0.0,
            value=defaults.monthly_arpu,
            step=10.0,
            format="%.2f",
            help="Average monthly revenue per active subscriber.",
        )
        gross_margin_pct = st.number_input(
            "Gross Margin (%)",
            min_value=0.0,
            max_value=100.0,
            value=round(defaults.gross_margin * 100, 4),
            step=1.0,
            format="%.1f",
            help="Revenue retained after direct variable costs.",
        )

        st.markdown("**Cost Structure**")
        monthly_payroll = st.number_input(
            "Monthly Payroll ($)",
            min_value=0.0,
            value=defaults.monthly_payroll,
            step=1_000.0,
            format="%.2f",
            help="Total monthly salary and benefits expense.",
        )
        other_monthly_opex = st.number_input(
            "Other Monthly OpEx ($)",
            min_value=0.0,
            value=defaults.other_monthly_opex,
            step=1_000.0,
            format="%.2f",
            help="Non-payroll recurring operating expenses.",
        )

        st.divider()
        st.caption(
            "Model subscription-based fintech financials, compare strategic "
            "scenarios, and surface actionable recommendations."
        )

    try:
        return build_business_inputs(
            company_name=company_name,
            starting_cash=float(starting_cash),
            starting_customers=int(starting_customers),
            monthly_arpu=float(monthly_arpu),
            churn_pct=float(churn_pct),
            cac=float(cac),
            monthly_marketing_spend=float(monthly_marketing_spend),
            gross_margin_pct=float(gross_margin_pct),
            monthly_payroll=float(monthly_payroll),
            other_monthly_opex=float(other_monthly_opex),
            projection_months=int(projection_months),
        )
    except ValidationError as exc:
        st.error(f"Invalid inputs: {exc.errors()[0]['msg']}")
        return None


def render_hero() -> None:
    """Render the app hero/header section."""
    st.markdown(
        '<div class="hero-title">RunwayOS</div>'
        '<div class="hero-subtitle">Fintech Strategy Simulator</div>'
        '<div class="hero-tagline">'
        "RunwayOS helps subscription businesses model runway, funding needs, "
        "unit economics, and strategic scenarios through deterministic "
        "financial simulation."
        "</div>",
        unsafe_allow_html=True,
    )


def _kpi_card(label: str, value: str, subtitle: str = "") -> str:
    """Return an HTML KPI card block with an optional explanatory subtitle."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    subtitle_html = (
        f'<div class="kpi-subtitle">{html.escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{safe_label}</div>'
        f'<div class="kpi-value">{safe_value}</div>'
        f"{subtitle_html}"
        f"</div>"
    )


def render_key_metrics(
    runway: int | None,
    funding_required: float,
    sustainable_break_even: int | None,
    ltv_to_cac: float | None,
    cac_payback: float | None,
    ending_cash: float,
) -> None:
    """Render the six key metrics as styled card blocks."""
    st.subheader("Business Health Snapshot")
    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)

    col1.markdown(
        _kpi_card(
            "Cash Runway",
            fmt_month_or(runway, "Exceeds horizon"),
            "Months before cash reaches zero",
        ),
        unsafe_allow_html=True,
    )
    col2.markdown(
        _kpi_card(
            "Funding Required",
            fmt_currency(funding_required),
            "Capital needed to cover cash shortfalls",
        ),
        unsafe_allow_html=True,
    )
    col3.markdown(
        _kpi_card(
            "Break-Even",
            fmt_month_or(sustainable_break_even, "Not reached"),
            "First month operations become self-sustaining",
        ),
        unsafe_allow_html=True,
    )
    col4.markdown(
        _kpi_card(
            "LTV / CAC",
            fmt_ratio(ltv_to_cac),
            "Lifetime value vs. acquisition cost (>3× is healthy)",
        ),
        unsafe_allow_html=True,
    )
    col5.markdown(
        _kpi_card(
            "CAC Payback",
            fmt_float_or_na(cac_payback, " months"),
            "Months to recover acquisition investment",
        ),
        unsafe_allow_html=True,
    )
    col6.markdown(
        _kpi_card(
            "Ending Cash",
            fmt_currency(ending_cash),
            "Cash balance at end of forecast horizon",
        ),
        unsafe_allow_html=True,
    )


def render_forecast_charts(forecast: pd.DataFrame) -> None:
    """Render cash runway, revenue, customer growth, and cumulative charts."""
    st.subheader("Forecast Charts")
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(cash_runway_chart(forecast), width="stretch")
    with col2:
        st.plotly_chart(
            revenue_and_operating_result_chart(forecast), width="stretch"
        )
    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(customer_growth_chart(forecast), width="stretch")
    with col4:
        st.plotly_chart(
            build_cumulative_performance_chart(forecast), width="stretch"
        )


def render_forecast_table(forecast: pd.DataFrame, rows: int = 12) -> None:
    """Render a preview of the monthly forecast table."""
    st.subheader("Forecast Preview — First 12 Months")
    display_cols = [
        "month",
        "ending_customers",
        "revenue",
        "gross_profit",
        "operating_result",
        "ending_cash",
    ]
    cols_present = [c for c in display_cols if c in forecast.columns]
    preview = forecast[cols_present].head(rows).copy()

    rename_map = {
        "month": "Month",
        "ending_customers": "Customers",
        "revenue": "Revenue",
        "gross_profit": "Gross Profit",
        "operating_result": "Op. Result",
        "ending_cash": "Ending Cash",
    }
    preview.rename(
        columns={k: v for k, v in rename_map.items() if k in preview.columns},
        inplace=True,
    )

    currency_cols = ["Revenue", "Gross Profit", "Op. Result", "Ending Cash"]
    format_dict = {c: "${:,.2f}" for c in currency_cols if c in preview.columns}
    if "Month" in preview.columns:
        format_dict["Month"] = "{:.0f}"
    if "Customers" in preview.columns:
        format_dict["Customers"] = "{:,.1f}"

    st.dataframe(
        preview.style.format(format_dict),
        width="stretch",
        hide_index=True,
    )

    st.download_button(
        label="Download Forecast CSV",
        data=dataframe_to_csv_bytes(forecast),
        file_name="runwayos_forecast.csv",
        mime="text/csv",
    )


def render_scenario_comparison(comparison: pd.DataFrame) -> None:
    """Render the scenario comparison table."""
    st.subheader("Scenario Comparison")

    display = pd.DataFrame()
    display["Scenario"] = comparison["scenario"]
    display["Description"] = comparison["description"]
    display["Runway"] = comparison["runway_month"].apply(
        lambda v: fmt_month_or(int_or_none(v), "Exceeds horizon")
    )
    display["Break-Even"] = comparison["sustainable_break_even_month"].apply(
        lambda v: fmt_month_or(int_or_none(v), "Not reached")
    )
    display["Funding Required"] = comparison["funding_required"].apply(
        lambda v: fmt_currency(float(v))
    )
    display["Ending Cash"] = comparison["ending_cash"].apply(
        lambda v: fmt_currency(float(v))
    )
    display["LTV/CAC"] = comparison["ltv_to_cac"].apply(
        lambda v: fmt_ratio(nan_to_none(v))
    )
    display["CAC Payback"] = comparison["cac_payback_period"].apply(
        lambda v: fmt_float_or_na(nan_to_none(v), " mo")
    )

    st.dataframe(display, width="stretch", hide_index=True)

    st.download_button(
        label="Download Scenario Comparison CSV",
        data=dataframe_to_csv_bytes(comparison),
        file_name="runwayos_scenario_comparison.csv",
        mime="text/csv",
    )


def render_scenario_charts(comparison: pd.DataFrame) -> None:
    """Render scenario comparison bar charts for cash and funding."""
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            scenario_ending_cash_chart(comparison), width="stretch"
        )
    with col2:
        st.plotly_chart(
            scenario_funding_required_chart(comparison), width="stretch"
        )


def render_strategy_insights(insights: list[str]) -> None:
    """Render strategy insights as a bullet list."""
    st.subheader("Strategic Signals")
    if not insights:
        st.info("No strategic signals detected for the current inputs.")
        return
    for insight in insights:
        st.markdown(f"- {insight}")


def render_strategy_memo(memo: str) -> None:
    """Render the strategy memo inside a styled bordered block."""
    st.subheader("Strategy Memo")
    st.caption("Deterministic analysis generated from your current business inputs.")
    safe_memo = html.escape(memo)
    st.markdown(
        f'<div class="memo-block">{safe_memo}</div>',
        unsafe_allow_html=True,
    )


def render_company_overview(
    company_name: str,
    starting_cash: float,
    starting_customers: int,
    projection_months: int,
) -> None:
    """Render a company overview section."""
    st.subheader("Company Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Company", company_name)
    col2.metric("Starting Cash", fmt_currency(starting_cash))
    col3.metric("Starting Customers", f"{starting_customers:,}")
    st.caption(f"Forecast horizon: {projection_months} months")


def build_custom_scenario(
    base_inputs: BusinessInputs,
    name: str,
    growth_adj_pct: float,
    churn_adj_pct: float,
    cac_adj_pct: float,
    arpu_adj_pct: float,
    fixed_costs_adj_pct: float,
    gross_margin_adj_pct: float,
) -> tuple[Scenario, list[str]]:
    """Build a custom Scenario by applying percentage adjustments to base_inputs.

    Multiplier adjustments (growth, churn, CAC, ARPU, fixed costs):
        new_value = base_value * (1 + adj_pct / 100)
    Gross margin uses an additive adjustment:
        new_gross_margin = base_gross_margin + adj_pct / 100

    Results are clamped to valid BusinessInputs bounds. Returns the Scenario and
    a list of warning strings for any field that was clamped.
    A blank name defaults to "Custom Scenario".
    """
    warnings: list[str] = []

    new_marketing = base_inputs.monthly_marketing_spend * (1.0 + growth_adj_pct / 100.0)
    new_churn = base_inputs.monthly_churn * (1.0 + churn_adj_pct / 100.0)
    new_cac = base_inputs.cac * (1.0 + cac_adj_pct / 100.0)
    new_arpu = base_inputs.monthly_arpu * (1.0 + arpu_adj_pct / 100.0)
    new_payroll = base_inputs.monthly_payroll * (1.0 + fixed_costs_adj_pct / 100.0)
    new_opex = base_inputs.other_monthly_opex * (1.0 + fixed_costs_adj_pct / 100.0)
    new_gross_margin = base_inputs.gross_margin + gross_margin_adj_pct / 100.0

    if new_churn < 0.0:
        warnings.append("Churn adjustment clamped: result was negative, set to 0%.")
        new_churn = 0.0
    elif new_churn > 1.0:
        warnings.append("Churn adjustment clamped: result exceeded 100%, set to 100%.")
        new_churn = 1.0

    if new_cac <= 0.0:
        warnings.append("CAC clamped: non-positive result, set to $0.01.")
        new_cac = 0.01

    if new_arpu < 0.0:
        warnings.append("ARPU adjustment clamped: result was negative, set to $0.")
        new_arpu = 0.0

    if new_marketing < 0.0:
        warnings.append("Growth adjustment clamped: marketing spend set to $0.")
        new_marketing = 0.0

    if new_payroll < 0.0:
        warnings.append("Fixed costs adjustment clamped: payroll set to $0.")
        new_payroll = 0.0

    if new_opex < 0.0:
        warnings.append("Fixed costs adjustment clamped: other OpEx set to $0.")
        new_opex = 0.0

    if new_gross_margin < 0.0:
        warnings.append("Gross margin clamped: negative result, set to 0%.")
        new_gross_margin = 0.0
    elif new_gross_margin > 1.0:
        warnings.append("Gross margin clamped: result exceeded 100%, set to 100%.")
        new_gross_margin = 1.0

    safe_name = name.strip() or "Custom Scenario"

    return (
        Scenario(
            name=safe_name,
            description="User-defined custom scenario.",
            adjustments=ScenarioAdjustments(
                monthly_churn=new_churn,
                cac=new_cac,
                monthly_marketing_spend=new_marketing,
                monthly_arpu=new_arpu,
                gross_margin=new_gross_margin,
                monthly_payroll=new_payroll,
                other_monthly_opex=new_opex,
            ),
        ),
        warnings,
    )


def render_custom_scenario_controls(base_inputs: BusinessInputs) -> Scenario | None:
    """Render the Custom Scenario expander in the Scenarios tab.

    Returns a Scenario when the custom scenario is enabled, else None.
    Warnings are displayed inline via st.warning for any clamped values.
    """
    with st.expander("Custom Scenario Builder"):
        enabled = st.checkbox("Include this scenario in the comparison", value=False)
        if not enabled:
            return None

        name = st.text_input("Scenario Name", value="Custom Scenario")

        st.markdown("**Adjust Assumptions** *(% change from base inputs)*")
        col1, col2 = st.columns(2)
        with col1:
            growth_adj = st.number_input(
                "Growth Adjustment (%)",
                value=0.0,
                step=5.0,
                format="%.1f",
                help="Monthly marketing spend multiplied by (1 + adj/100).",
            )
            churn_adj = st.number_input(
                "Churn Adjustment (%)",
                value=0.0,
                step=5.0,
                format="%.1f",
                help="Monthly churn rate multiplied by (1 + adj/100).",
            )
            cac_adj = st.number_input(
                "CAC Adjustment (%)",
                value=0.0,
                step=5.0,
                format="%.1f",
                help="Customer acquisition cost multiplied by (1 + adj/100).",
            )
        with col2:
            arpu_adj = st.number_input(
                "ARPU Adjustment (%)",
                value=0.0,
                step=5.0,
                format="%.1f",
                help="Monthly ARPU multiplied by (1 + adj/100).",
            )
            fixed_costs_adj = st.number_input(
                "Fixed Costs Adjustment (%)",
                value=0.0,
                step=5.0,
                format="%.1f",
                help="Payroll and other OpEx multiplied by (1 + adj/100).",
            )
            gross_margin_adj = st.number_input(
                "Gross Margin Adjustment (%)",
                value=0.0,
                step=1.0,
                format="%.1f",
                help="Gross margin shifted by adj/100 (e.g. +3 raises 70% → 73%).",
            )

        scenario, scenario_warnings = build_custom_scenario(
            base_inputs,
            name,
            growth_adj,
            churn_adj,
            cac_adj,
            arpu_adj,
            fixed_costs_adj,
            gross_margin_adj,
        )

        for warning in scenario_warnings:
            st.warning(warning)

        return scenario
