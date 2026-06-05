"""Unit tests for BusinessInputs validation."""

import pytest
from pydantic import ValidationError

from src.domain.models import BusinessInputs

_VALID = {
    "company_name": "Acme Corp",
    "starting_cash": 100_000.0,
    "starting_customers": 50,
    "monthly_arpu": 100.0,
    "monthly_churn": 0.05,
    "cac": 500.0,
    "monthly_marketing_spend": 10_000.0,
    "gross_margin": 0.70,
    "monthly_payroll": 50_000.0,
    "other_monthly_opex": 5_000.0,
    "projection_months": 12,
}


def _make(**overrides) -> dict:
    return {**_VALID, **overrides}


def test_valid_inputs_accepted():
    model = BusinessInputs(**_VALID)
    assert model.company_name == "Acme Corp"
    assert model.projection_months == 12


def test_company_name_trimmed():
    model = BusinessInputs(**_make(company_name="  Acme Corp  "))
    assert model.company_name == "Acme Corp"


@pytest.mark.parametrize("name", ["", "   ", "\t", "\n", "\t\n "])
def test_empty_or_whitespace_company_name_rejected(name):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(company_name=name))


@pytest.mark.parametrize(
    "field, value",
    [
        ("starting_cash", -1.0),
        ("monthly_arpu", -0.01),
        ("monthly_marketing_spend", -100.0),
        ("monthly_payroll", -1.0),
        ("other_monthly_opex", -500.0),
    ],
)
def test_negative_monetary_inputs_rejected(field, value):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(**{field: value}))


def test_negative_starting_customers_rejected():
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(starting_customers=-1))


@pytest.mark.parametrize("churn", [-0.001, 1.001])
def test_churn_out_of_range_rejected(churn):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(monthly_churn=churn))


@pytest.mark.parametrize("margin", [-0.001, 1.001])
def test_gross_margin_out_of_range_rejected(margin):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(gross_margin=margin))


@pytest.mark.parametrize("cac", [0.0, -100.0])
def test_cac_zero_or_negative_rejected(cac):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(cac=cac))


@pytest.mark.parametrize("months", [0, -1])
def test_projection_months_zero_or_negative_rejected(months):
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(projection_months=months))


def test_zero_churn_accepted():
    model = BusinessInputs(**_make(monthly_churn=0.0))
    assert model.monthly_churn == 0.0


def test_zero_marketing_spend_accepted():
    model = BusinessInputs(**_make(monthly_marketing_spend=0.0))
    assert model.monthly_marketing_spend == 0.0


def test_extra_fields_rejected():
    with pytest.raises(ValidationError):
        BusinessInputs(**_make(unexpected_field="oops"))
