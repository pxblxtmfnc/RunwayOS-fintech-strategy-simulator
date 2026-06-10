"""Tests for the build_business_inputs helper in UI components."""

import pytest
from pydantic import ValidationError

from src.ui.components import build_business_inputs

_VALID_KWARGS = dict(
    company_name="Test Co",
    starting_cash=500_000.0,
    starting_customers=100,
    monthly_arpu=200.0,
    churn_pct=2.5,
    cac=1_000.0,
    monthly_marketing_spend=10_000.0,
    gross_margin_pct=75.0,
    monthly_payroll=50_000.0,
    other_monthly_opex=5_000.0,
    projection_months=12,
)


def test_build_business_inputs_converts_churn_pct():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.monthly_churn == pytest.approx(0.025)


def test_build_business_inputs_converts_gross_margin_pct():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.gross_margin == pytest.approx(0.75)


def test_build_business_inputs_passes_through_other_fields():
    bi = build_business_inputs(**_VALID_KWARGS)
    assert bi.company_name == "Test Co"
    assert bi.starting_cash == 500_000.0
    assert bi.starting_customers == 100
    assert bi.monthly_arpu == 200.0
    assert bi.cac == 1_000.0
    assert bi.monthly_marketing_spend == 10_000.0
    assert bi.monthly_payroll == 50_000.0
    assert bi.other_monthly_opex == 5_000.0
    assert bi.projection_months == 12


def test_build_business_inputs_blank_company_name_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "company_name": "   "})


def test_build_business_inputs_zero_cac_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "cac": 0.0})


def test_build_business_inputs_negative_projection_months_raises():
    with pytest.raises(ValidationError):
        build_business_inputs(**{**_VALID_KWARGS, "projection_months": 0})


def test_build_business_inputs_churn_100_pct_is_valid():
    bi = build_business_inputs(**{**_VALID_KWARGS, "churn_pct": 100.0})
    assert bi.monthly_churn == pytest.approx(1.0)


def test_build_business_inputs_zero_churn_is_valid():
    bi = build_business_inputs(**{**_VALID_KWARGS, "churn_pct": 0.0})
    assert bi.monthly_churn == pytest.approx(0.0)
