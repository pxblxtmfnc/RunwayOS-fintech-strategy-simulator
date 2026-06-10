"""Streamlit UI components for RunwayOS."""

import pandas as pd
import streamlit as st

from src.ui.formatting import (
    fmt_currency,
    fmt_float_or_na,
    fmt_month_or,
    fmt_ratio,
    int_or_none,
    nan_to_none,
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


def render_key_metrics(
    runway: int | None,
    funding_required: float,
    sustainable_break_even: int | None,
    ltv_to_cac: float | None,
    cac_payback: float | None,
    ending_cash: float,
) -> None:
    """Render the six key metrics as st.metric cards."""
    st.subheader("Key Metrics")
    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)

    col1.metric("Runway", fmt_month_or(runway, "Exceeds horizon"))
    col2.metric("Funding Required", fmt_currency(funding_required))
    col3.metric(
        "Sustainable Break-Even",
        fmt_month_or(sustainable_break_even, "Not reached"),
    )
    col4.metric("LTV / CAC", fmt_ratio(ltv_to_cac))
    col5.metric("CAC Payback", fmt_float_or_na(cac_payback, " months"))
    col6.metric("Ending Cash", fmt_currency(ending_cash))


def render_forecast_table(forecast: pd.DataFrame, rows: int = 12) -> None:
    """Render a preview of the monthly forecast table."""
    st.subheader("Forecast Table (first 12 months)")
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

    st.dataframe(preview.style.format(format_dict), width="stretch")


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


def render_strategy_insights(insights: list[str]) -> None:
    """Render strategy insights as a bullet list."""
    st.subheader("Strategic Insights")
    if not insights:
        st.info("No insights generated.")
        return
    for insight in insights:
        st.markdown(f"- {insight}")


def render_strategy_memo(memo: str) -> None:
    """Render the strategy memo as preformatted plain text."""
    st.subheader("Strategy Memo")
    st.text(memo)
