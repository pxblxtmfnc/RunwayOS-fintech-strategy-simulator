"""Unit tests for the NovaPay Analytics demo data."""

from src.data.demo import get_demo_business_inputs


def test_demo_exact_values():
    demo = get_demo_business_inputs()
    assert demo.company_name == "NovaPay Analytics"
    assert demo.starting_cash == 1_500_000.0
    assert demo.starting_customers == 300
    assert demo.monthly_arpu == 450.0
    assert demo.monthly_churn == 0.025
    assert demo.cac == 3_000.0
    assert demo.monthly_marketing_spend == 90_000.0
    assert demo.gross_margin == 0.78
    assert demo.monthly_payroll == 130_000.0
    assert demo.other_monthly_opex == 35_000.0
    assert demo.projection_months == 36


def test_demo_returns_new_instance_each_call():
    a = get_demo_business_inputs()
    b = get_demo_business_inputs()
    assert a is not b
