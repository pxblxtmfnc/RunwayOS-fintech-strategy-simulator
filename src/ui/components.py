"""Streamlit UI components for RunwayOS."""

import html

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from src.domain.models import BusinessInputs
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

        company_name = st.text_input("Company Name", value=defaults.company_name)
        projection_months = st.number_input(
            "Projection Months",
            min_value=1,
            max_value=120,
            value=defaults.projection_months,
            step=1,
        )

        st.divider()
        st.markdown("**Financial Inputs**")

        starting_cash = st.number_input(
            "Starting Cash ($)",
            min_value=0.0,
            value=defaults.starting_cash,
            step=10_000.0,
            format="%.2f",
        )
        starting_customers = st.number_input(
            "Starting Customers",
            min_value=0,
            value=defaults.starting_customers,
            step=10,
        )
        monthly_arpu = st.number_input(
            "Monthly ARPU ($)",
            min_value=0.0,
            value=defaults.monthly_arpu,
            step=10.0,
            format="%.2f",
        )
        churn_pct = st.number_input(
            "Monthly Churn (%)",
            min_value=0.0,
            max_value=100.0,
            value=round(defaults.monthly_churn * 100, 4),
            step=0.1,
            format="%.1f",
        )
        cac = st.number_input(
            "CAC ($)",
            min_value=0.01,
            value=defaults.cac,
            step=100.0,
            format="%.2f",
        )
        monthly_marketing_spend = st.number_input(
            "Monthly Marketing Spend ($)",
            min_value=0.0,
            value=defaults.monthly_marketing_spend,
            step=1_000.0,
            format="%.2f",
        )
        gross_margin_pct = st.number_input(
            "Gross Margin (%)",
            min_value=0.0,
            max_value=100.0,
            value=round(defaults.gross_margin * 100, 4),
            step=1.0,
            format="%.1f",
        )
        monthly_payroll = st.number_input(
            "Monthly Payroll ($)",
            min_value=0.0,
            value=defaults.monthly_payroll,
            step=1_000.0,
            format="%.2f",
        )
        other_monthly_opex = st.number_input(
            "Other Monthly OpEx ($)",
            min_value=0.0,
            value=defaults.other_monthly_opex,
            step=1_000.0,
            format="%.2f",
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
        "Model your subscription fintech’s runway, compare scenarios, "
        "and generate a strategy memo — all in one place."
        "</div>",
        unsafe_allow_html=True,
    )


def _kpi_card(label: str, value: str) -> str:
    """Return an HTML KPI card block."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-label">{safe_label}</div>'
        f'<div class="kpi-value">{safe_value}</div>'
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
    st.subheader("Key Metrics")
    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)

    col1.markdown(
        _kpi_card("Runway", fmt_month_or(runway, "Exceeds horizon")),
        unsafe_allow_html=True,
    )
    col2.markdown(
        _kpi_card("Funding Required", fmt_currency(funding_required)),
        unsafe_allow_html=True,
    )
    col3.markdown(
        _kpi_card("Break-Even", fmt_month_or(sustainable_break_even, "Not reached")),
        unsafe_allow_html=True,
    )
    col4.markdown(
        _kpi_card("LTV / CAC", fmt_ratio(ltv_to_cac)),
        unsafe_allow_html=True,
    )
    col5.markdown(
        _kpi_card("CAC Payback", fmt_float_or_na(cac_payback, " months")),
        unsafe_allow_html=True,
    )
    col6.markdown(
        _kpi_card("Ending Cash", fmt_currency(ending_cash)),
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
    st.subheader("Strategic Insights")
    if not insights:
        st.info("No insights generated.")
        return
    for insight in insights:
        st.markdown(f"- {insight}")


def render_strategy_memo(memo: str) -> None:
    """Render the strategy memo inside a styled bordered block."""
    st.subheader("Strategy Memo")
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
