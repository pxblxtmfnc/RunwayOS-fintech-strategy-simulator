"""Unit tests for the scenario engine."""

import pandas as pd
import pytest
from pydantic import ValidationError

from src.data.demo import get_demo_business_inputs
from src.domain.models import BusinessInputs
from src.engine.scenarios import (
    COMPARISON_COLUMNS,
    Scenario,
    ScenarioAdjustments,
    apply_scenario,
    compare_scenarios,
    generate_scenario_forecast,
    get_demo_scenarios,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

_BASE_INPUTS = {
    "company_name": "Test Corp",
    "starting_cash": 500_000.0,
    "starting_customers": 200,
    "monthly_arpu": 300.0,
    "monthly_churn": 0.03,
    "cac": 2_000.0,
    "monthly_marketing_spend": 60_000.0,
    "gross_margin": 0.75,
    "monthly_payroll": 80_000.0,
    "other_monthly_opex": 20_000.0,
    "projection_months": 12,
}


def _inputs(**overrides) -> BusinessInputs:
    return BusinessInputs(**{**_BASE_INPUTS, **overrides})


def _scenario(name="Test", description="A test scenario", **adj_kwargs) -> Scenario:
    return Scenario(
        name=name,
        description=description,
        adjustments=ScenarioAdjustments(**adj_kwargs),
    )


# ---------------------------------------------------------------------------
# ScenarioAdjustments — valid inputs
# ---------------------------------------------------------------------------


def test_scenario_adjustments_defaults_all_none():
    adj = ScenarioAdjustments()
    assert adj.monthly_churn is None
    assert adj.cac is None
    assert adj.monthly_marketing_spend is None
    assert adj.monthly_arpu is None
    assert adj.gross_margin is None
    assert adj.monthly_payroll is None
    assert adj.other_monthly_opex is None


def test_scenario_adjustments_partial_fields():
    adj = ScenarioAdjustments(monthly_churn=0.02, cac=2_500.0)
    assert adj.monthly_churn == pytest.approx(0.02)
    assert adj.cac == pytest.approx(2_500.0)
    assert adj.monthly_arpu is None


def test_scenario_adjustments_all_fields_valid():
    adj = ScenarioAdjustments(
        monthly_churn=0.03,
        cac=2_500.0,
        monthly_marketing_spend=100_000.0,
        monthly_arpu=500.0,
        gross_margin=0.80,
        monthly_payroll=120_000.0,
        other_monthly_opex=30_000.0,
    )
    assert adj.monthly_churn == pytest.approx(0.03)
    assert adj.cac == pytest.approx(2_500.0)
    assert adj.monthly_marketing_spend == pytest.approx(100_000.0)
    assert adj.monthly_arpu == pytest.approx(500.0)
    assert adj.gross_margin == pytest.approx(0.80)
    assert adj.monthly_payroll == pytest.approx(120_000.0)
    assert adj.other_monthly_opex == pytest.approx(30_000.0)


def test_scenario_adjustments_boundary_churn_zero():
    adj = ScenarioAdjustments(monthly_churn=0.0)
    assert adj.monthly_churn == pytest.approx(0.0)


def test_scenario_adjustments_boundary_churn_one():
    adj = ScenarioAdjustments(monthly_churn=1.0)
    assert adj.monthly_churn == pytest.approx(1.0)


def test_scenario_adjustments_boundary_gross_margin_zero():
    adj = ScenarioAdjustments(gross_margin=0.0)
    assert adj.gross_margin == pytest.approx(0.0)


def test_scenario_adjustments_boundary_gross_margin_one():
    adj = ScenarioAdjustments(gross_margin=1.0)
    assert adj.gross_margin == pytest.approx(1.0)


def test_scenario_adjustments_zero_marketing_spend_valid():
    adj = ScenarioAdjustments(monthly_marketing_spend=0.0)
    assert adj.monthly_marketing_spend == pytest.approx(0.0)


def test_scenario_adjustments_zero_arpu_valid():
    adj = ScenarioAdjustments(monthly_arpu=0.0)
    assert adj.monthly_arpu == pytest.approx(0.0)


def test_scenario_adjustments_zero_payroll_valid():
    adj = ScenarioAdjustments(monthly_payroll=0.0)
    assert adj.monthly_payroll == pytest.approx(0.0)


def test_scenario_adjustments_zero_opex_valid():
    adj = ScenarioAdjustments(other_monthly_opex=0.0)
    assert adj.other_monthly_opex == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# ScenarioAdjustments — invalid values
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("churn", [-0.001, 1.001])
def test_scenario_adjustments_invalid_churn(churn):
    with pytest.raises(ValidationError):
        ScenarioAdjustments(monthly_churn=churn)


@pytest.mark.parametrize("cac", [0.0, -100.0])
def test_scenario_adjustments_invalid_cac(cac):
    with pytest.raises(ValidationError):
        ScenarioAdjustments(cac=cac)


def test_scenario_adjustments_invalid_negative_marketing_spend():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(monthly_marketing_spend=-1.0)


def test_scenario_adjustments_invalid_negative_arpu():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(monthly_arpu=-0.01)


@pytest.mark.parametrize("margin", [-0.001, 1.001])
def test_scenario_adjustments_invalid_gross_margin(margin):
    with pytest.raises(ValidationError):
        ScenarioAdjustments(gross_margin=margin)


def test_scenario_adjustments_invalid_negative_payroll():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(monthly_payroll=-500.0)


def test_scenario_adjustments_invalid_negative_opex():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(other_monthly_opex=-1.0)


# ---------------------------------------------------------------------------
# ScenarioAdjustments — extra fields rejected
# ---------------------------------------------------------------------------


def test_scenario_adjustments_extra_field_rejected():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(unexpected_field="oops")


def test_scenario_adjustments_rejects_company_name():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(company_name="Hack Corp")


def test_scenario_adjustments_rejects_starting_cash():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(starting_cash=999_999.0)


def test_scenario_adjustments_rejects_starting_customers():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(starting_customers=500)


def test_scenario_adjustments_rejects_projection_months():
    with pytest.raises(ValidationError):
        ScenarioAdjustments(projection_months=24)


# ---------------------------------------------------------------------------
# Scenario — valid
# ---------------------------------------------------------------------------


def test_scenario_valid():
    s = _scenario()
    assert s.name == "Test"
    assert s.description == "A test scenario"
    assert isinstance(s.adjustments, ScenarioAdjustments)


def test_scenario_name_trimmed():
    s = _scenario(name="  Trimmed Name  ")
    assert s.name == "Trimmed Name"


def test_scenario_description_trimmed():
    s = _scenario(description="  Some description.  ")
    assert s.description == "Some description."


# ---------------------------------------------------------------------------
# Scenario — empty name and description rejected
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["", "   ", "\t", "\n"])
def test_scenario_empty_name_rejected(name):
    with pytest.raises(ValidationError):
        Scenario(name=name, description="Valid", adjustments=ScenarioAdjustments())


@pytest.mark.parametrize("description", ["", "   ", "\t", "\n"])
def test_scenario_empty_description_rejected(description):
    with pytest.raises(ValidationError):
        Scenario(
            name="Valid",
            description=description,
            adjustments=ScenarioAdjustments(),
        )


# ---------------------------------------------------------------------------
# Scenario — extra fields rejected
# ---------------------------------------------------------------------------


def test_scenario_extra_field_rejected():
    with pytest.raises(ValidationError):
        Scenario(
            name="Test",
            description="Valid",
            adjustments=ScenarioAdjustments(),
            extra_field="oops",
        )


# ---------------------------------------------------------------------------
# apply_scenario — correctness
# ---------------------------------------------------------------------------


def test_apply_scenario_changes_only_provided_values():
    base = _inputs()
    scenario = _scenario(monthly_churn=0.01, monthly_payroll=50_000.0)
    result = apply_scenario(base, scenario)

    assert result.monthly_churn == pytest.approx(0.01)
    assert result.monthly_payroll == pytest.approx(50_000.0)
    # Unchanged fields remain identical to the base
    assert result.monthly_arpu == pytest.approx(base.monthly_arpu)
    assert result.cac == pytest.approx(base.cac)
    assert result.monthly_marketing_spend == pytest.approx(base.monthly_marketing_spend)
    assert result.gross_margin == pytest.approx(base.gross_margin)
    assert result.other_monthly_opex == pytest.approx(base.other_monthly_opex)


def test_apply_scenario_preserves_company_name():
    base = _inputs()
    result = apply_scenario(base, _scenario(monthly_churn=0.01))
    assert result.company_name == base.company_name


def test_apply_scenario_preserves_starting_cash():
    base = _inputs()
    result = apply_scenario(base, _scenario(monthly_arpu=200.0))
    assert result.starting_cash == pytest.approx(base.starting_cash)


def test_apply_scenario_preserves_starting_customers():
    base = _inputs()
    result = apply_scenario(base, _scenario(monthly_arpu=200.0))
    assert result.starting_customers == base.starting_customers


def test_apply_scenario_preserves_projection_months():
    base = _inputs()
    result = apply_scenario(base, _scenario(monthly_churn=0.01))
    assert result.projection_months == base.projection_months


def test_apply_scenario_does_not_mutate_base_inputs():
    base = _inputs()
    original_dump = base.model_dump()
    apply_scenario(base, _scenario(monthly_churn=0.01, monthly_arpu=200.0))
    assert base.model_dump() == original_dump


def test_apply_scenario_returns_new_instance():
    base = _inputs()
    result = apply_scenario(base, _scenario())
    assert result is not base


def test_apply_scenario_no_adjustments_returns_equivalent_inputs():
    base = _inputs()
    result = apply_scenario(base, _scenario())
    assert result is not base
    assert result.model_dump() == base.model_dump()


def test_apply_scenario_returns_business_inputs_instance():
    base = _inputs()
    result = apply_scenario(base, _scenario(monthly_churn=0.02))
    assert isinstance(result, BusinessInputs)


# ---------------------------------------------------------------------------
# get_demo_scenarios
# ---------------------------------------------------------------------------


EXPECTED_DEMO_NAMES = [
    "Base Case",
    "Retention Improvement",
    "Growth Push",
    "Cost Discipline",
    "Stress Case",
]


def test_get_demo_scenarios_returns_expected_names():
    scenarios = get_demo_scenarios()
    assert [s.name for s in scenarios] == EXPECTED_DEMO_NAMES


def test_get_demo_scenarios_returns_five_scenarios():
    assert len(get_demo_scenarios()) == 5


def test_get_demo_scenarios_returns_new_instances_on_each_call():
    first = get_demo_scenarios()
    second = get_demo_scenarios()
    assert first is not second
    for a, b in zip(first, second):
        assert a is not b


def test_get_demo_scenarios_base_case_has_no_adjustments():
    base_case = get_demo_scenarios()[0]
    adj = base_case.adjustments.model_dump()
    assert all(v is None for v in adj.values())


def test_get_demo_scenarios_retention_improvement_sets_churn():
    retention = get_demo_scenarios()[1]
    assert retention.adjustments.monthly_churn == pytest.approx(0.015)


def test_get_demo_scenarios_growth_push_sets_marketing():
    growth = get_demo_scenarios()[2]
    assert growth.adjustments.monthly_marketing_spend == pytest.approx(130_000.0)


def test_get_demo_scenarios_cost_discipline_sets_payroll_and_opex():
    cost = get_demo_scenarios()[3]
    assert cost.adjustments.monthly_payroll == pytest.approx(110_000.0)
    assert cost.adjustments.other_monthly_opex == pytest.approx(25_000.0)


def test_get_demo_scenarios_stress_case_sets_churn_and_cac():
    stress = get_demo_scenarios()[4]
    assert stress.adjustments.monthly_churn == pytest.approx(0.04)
    assert stress.adjustments.cac == pytest.approx(4_000.0)


# ---------------------------------------------------------------------------
# generate_scenario_forecast
# ---------------------------------------------------------------------------


def test_generate_scenario_forecast_returns_dataframe():
    base = _inputs()
    df = generate_scenario_forecast(base, _scenario())
    assert isinstance(df, pd.DataFrame)


def test_generate_scenario_forecast_returns_expected_row_count():
    base = _inputs(projection_months=12)
    df = generate_scenario_forecast(base, _scenario())
    assert len(df) == 12


def test_generate_scenario_forecast_row_count_matches_projection_months():
    for months in (1, 6, 24):
        base = _inputs(projection_months=months)
        df = generate_scenario_forecast(base, _scenario())
        assert len(df) == months


def test_generate_scenario_forecast_reflects_churn_change():
    base = _inputs(monthly_churn=0.05)
    low_churn = _scenario(monthly_churn=0.01)
    high_churn = _scenario(monthly_churn=0.08)

    df_low = generate_scenario_forecast(base, low_churn)
    df_high = generate_scenario_forecast(base, high_churn)

    # Lower churn should produce more ending customers
    assert df_low["ending_customers"].iloc[-1] > df_high["ending_customers"].iloc[-1]


def test_generate_scenario_forecast_does_not_mutate_base():
    base = _inputs()
    original = base.model_dump()
    generate_scenario_forecast(base, _scenario(monthly_churn=0.01))
    assert base.model_dump() == original


def test_generate_scenario_forecast_does_not_mutate_scenario():
    base = _inputs()
    scenario = _scenario(monthly_churn=0.02)
    original_adj = scenario.adjustments.model_dump()
    generate_scenario_forecast(base, scenario)
    assert scenario.adjustments.model_dump() == original_adj


# ---------------------------------------------------------------------------
# compare_scenarios — structure
# ---------------------------------------------------------------------------


def test_compare_scenarios_returns_dataframe():
    result = compare_scenarios(_inputs(), [_scenario()])
    assert isinstance(result, pd.DataFrame)


def test_compare_scenarios_exact_columns_in_order():
    result = compare_scenarios(_inputs(), [_scenario()])
    assert list(result.columns) == COMPARISON_COLUMNS


def test_compare_scenarios_one_row_per_scenario():
    scenarios = [_scenario("A"), _scenario("B"), _scenario("C")]
    result = compare_scenarios(_inputs(), scenarios)
    assert len(result) == 3


def test_compare_scenarios_preserves_scenario_order():
    scenarios = [_scenario("Alpha"), _scenario("Beta"), _scenario("Gamma")]
    result = compare_scenarios(_inputs(), scenarios)
    assert list(result["scenario"]) == ["Alpha", "Beta", "Gamma"]


def test_compare_scenarios_empty_list_returns_empty_dataframe():
    result = compare_scenarios(_inputs(), [])
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 0
    assert list(result.columns) == COMPARISON_COLUMNS


def test_compare_scenarios_scenario_names_in_output():
    scenarios = [
        _scenario("S1", monthly_churn=0.01),
        _scenario("S2", monthly_churn=0.05),
    ]
    result = compare_scenarios(_inputs(), scenarios)
    assert list(result["scenario"]) == ["S1", "S2"]


def test_compare_scenarios_does_not_mutate_base_inputs():
    base = _inputs()
    original = base.model_dump()
    compare_scenarios(base, [_scenario(monthly_churn=0.02)])
    assert base.model_dump() == original


def test_compare_scenarios_returns_new_dataframe_each_call():
    base = _inputs()
    scenarios = [_scenario()]
    df1 = compare_scenarios(base, scenarios)
    df2 = compare_scenarios(base, scenarios)
    assert df1 is not df2


# ---------------------------------------------------------------------------
# compare_scenarios — metrics use scenario-adjusted inputs
# ---------------------------------------------------------------------------


def test_compare_scenarios_ltv_reflects_adjusted_churn():
    """LTV uses scenario churn, not base churn."""
    base = _inputs(monthly_churn=0.05)
    # LTV = arpu * gross_margin / churn
    # With churn=0.02: LTV = 300 * 0.75 / 0.02 = 11_250
    # With churn=0.05: LTV = 300 * 0.75 / 0.05 = 4_500
    low_churn_scenario = _scenario("Low", monthly_churn=0.02)
    high_churn_scenario = _scenario("High", monthly_churn=0.05)

    result = compare_scenarios(base, [low_churn_scenario, high_churn_scenario])
    low_ltv = result.loc[result["scenario"] == "Low", "ltv"].iloc[0]
    high_ltv = result.loc[result["scenario"] == "High", "ltv"].iloc[0]
    assert low_ltv == pytest.approx(11_250.0)
    assert high_ltv == pytest.approx(4_500.0)


def test_compare_scenarios_ltv_to_cac_reflects_adjusted_cac():
    """LTV-to-CAC ratio uses scenario CAC, not base CAC."""
    base = _inputs(
        cac=2_000.0, monthly_churn=0.03, monthly_arpu=300.0, gross_margin=0.75
    )
    # LTV = 300 * 0.75 / 0.03 = 7_500
    # With cac=1_000: ratio = 7_500 / 1_000 = 7.5
    # With cac=3_000: ratio = 7_500 / 3_000 = 2.5
    cheap_cac = _scenario("Cheap", cac=1_000.0)
    expensive_cac = _scenario("Expensive", cac=3_000.0)

    result = compare_scenarios(base, [cheap_cac, expensive_cac])
    cheap_mask = result["scenario"] == "Cheap"
    expensive_mask = result["scenario"] == "Expensive"
    cheap_ratio = result.loc[cheap_mask, "ltv_to_cac"].iloc[0]
    expensive_ratio = result.loc[expensive_mask, "ltv_to_cac"].iloc[0]
    assert cheap_ratio == pytest.approx(7.5)
    assert expensive_ratio == pytest.approx(2.5)


# ---------------------------------------------------------------------------
# Demo scenario sensibility tests
# ---------------------------------------------------------------------------


def test_retention_improvement_has_higher_ending_customers_than_base_case():
    base = get_demo_business_inputs()
    scenarios = get_demo_scenarios()
    result = compare_scenarios(base, scenarios)

    base_mask = result["scenario"] == "Base Case"
    retention_mask = result["scenario"] == "Retention Improvement"
    base_customers = result.loc[base_mask, "ending_customers"].iloc[0]
    retention_customers = result.loc[retention_mask, "ending_customers"].iloc[0]

    assert retention_customers > base_customers


def test_cost_discipline_requires_less_funding_than_base_case():
    base = get_demo_business_inputs()
    scenarios = get_demo_scenarios()
    result = compare_scenarios(base, scenarios)

    base_mask = result["scenario"] == "Base Case"
    cost_mask = result["scenario"] == "Cost Discipline"
    base_funding = result.loc[base_mask, "funding_required"].iloc[0]
    cost_funding = result.loc[cost_mask, "funding_required"].iloc[0]

    assert cost_funding < base_funding


def test_stress_case_has_worse_ending_cash_than_base_case():
    base = get_demo_business_inputs()
    scenarios = get_demo_scenarios()
    result = compare_scenarios(base, scenarios)

    base_cash = result.loc[result["scenario"] == "Base Case", "ending_cash"].iloc[0]
    stress_cash = result.loc[result["scenario"] == "Stress Case", "ending_cash"].iloc[0]

    assert stress_cash < base_cash


def test_demo_comparison_has_five_rows():
    base = get_demo_business_inputs()
    result = compare_scenarios(base, get_demo_scenarios())
    assert len(result) == 5


def test_demo_comparison_columns_in_order():
    base = get_demo_business_inputs()
    result = compare_scenarios(base, get_demo_scenarios())
    assert list(result.columns) == COMPARISON_COLUMNS
