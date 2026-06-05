"""Demo data for RunwayOS — NovaPay Analytics scenario."""

from src.domain.models import BusinessInputs


def get_demo_business_inputs() -> BusinessInputs:
    """Return a new BusinessInputs instance for the NovaPay Analytics demo company."""
    return BusinessInputs(
        company_name="NovaPay Analytics",
        starting_cash=1_500_000.0,
        starting_customers=300,
        monthly_arpu=450.0,
        monthly_churn=0.025,
        cac=3_000.0,
        monthly_marketing_spend=90_000.0,
        gross_margin=0.78,
        monthly_payroll=130_000.0,
        other_monthly_opex=35_000.0,
        projection_months=36,
    )
