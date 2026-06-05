"""Monthly financial forecasting engine for subscription-based fintechs."""

import pandas as pd

from src.domain.models import BusinessInputs

FORECAST_COLUMNS = [
    "month",
    "beginning_customers",
    "new_customers",
    "churned_customers",
    "ending_customers",
    "average_customers",
    "monthly_arpu",
    "revenue",
    "gross_margin",
    "gross_profit",
    "monthly_marketing_spend",
    "monthly_payroll",
    "other_monthly_opex",
    "operating_result",
    "beginning_cash",
    "ending_cash",
]


def generate_monthly_forecast(inputs: BusinessInputs) -> pd.DataFrame:
    """Generate a month-by-month financial forecast for a subscription fintech.

    Returns a DataFrame with one row per projected month. Customer counts are
    fractional by design — this is a strategic simulation, not ledger accounting.
    Customers are floored at zero; cash may go negative and the forecast continues.
    """
    rows: list[dict] = []
    beginning_customers = float(inputs.starting_customers)
    beginning_cash = inputs.starting_cash

    for month in range(1, inputs.projection_months + 1):
        new_customers = inputs.monthly_marketing_spend / inputs.cac
        churned_customers = beginning_customers * inputs.monthly_churn
        raw_ending = beginning_customers + new_customers - churned_customers
        ending_customers = max(0.0, raw_ending)
        average_customers = (beginning_customers + ending_customers) / 2

        revenue = average_customers * inputs.monthly_arpu
        gross_profit = revenue * inputs.gross_margin
        operating_result = (
            gross_profit
            - inputs.monthly_marketing_spend
            - inputs.monthly_payroll
            - inputs.other_monthly_opex
        )
        ending_cash = beginning_cash + operating_result

        rows.append(
            {
                "month": month,
                "beginning_customers": beginning_customers,
                "new_customers": new_customers,
                "churned_customers": churned_customers,
                "ending_customers": ending_customers,
                "average_customers": average_customers,
                "monthly_arpu": inputs.monthly_arpu,
                "revenue": revenue,
                "gross_margin": inputs.gross_margin,
                "gross_profit": gross_profit,
                "monthly_marketing_spend": inputs.monthly_marketing_spend,
                "monthly_payroll": inputs.monthly_payroll,
                "other_monthly_opex": inputs.other_monthly_opex,
                "operating_result": operating_result,
                "beginning_cash": beginning_cash,
                "ending_cash": ending_cash,
            }
        )

        beginning_customers = ending_customers
        beginning_cash = ending_cash

    return pd.DataFrame(rows, columns=FORECAST_COLUMNS)
