"""Tests for the custom scenario controls feature."""

from unittest.mock import MagicMock, patch

import pytest

from src.data.demo import get_demo_business_inputs
from src.domain.models import BusinessInputs
from src.engine.scenarios import Scenario, compare_scenarios, get_demo_scenarios
from src.ui.components import (
    build_custom_scenario,
    render_custom_scenario_controls,
)
from src.ui.formatting import dataframe_to_csv_bytes

_BASE_INPUT_DATA = {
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


def _base_inputs(**overrides) -> BusinessInputs:
    return BusinessInputs(**{**_BASE_INPUT_DATA, **overrides})


# ---------------------------------------------------------------------------
# build_custom_scenario — transformation logic
# ---------------------------------------------------------------------------


class TestBuildCustomScenario:
    def test_zero_adjustments_preserves_base_values(self):
        base = _base_inputs()
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, 0)
        adj = scenario.adjustments
        assert adj.monthly_churn == pytest.approx(base.monthly_churn)
        assert adj.cac == pytest.approx(base.cac)
        assert adj.monthly_marketing_spend == pytest.approx(
            base.monthly_marketing_spend
        )
        assert adj.monthly_arpu == pytest.approx(base.monthly_arpu)
        assert adj.gross_margin == pytest.approx(base.gross_margin)
        assert adj.monthly_payroll == pytest.approx(base.monthly_payroll)
        assert adj.other_monthly_opex == pytest.approx(base.other_monthly_opex)
        assert warnings == []

    def test_growth_adjustment_multiplies_marketing_spend(self):
        base = _base_inputs(monthly_marketing_spend=60_000.0)
        scenario, warnings = build_custom_scenario(base, "Test", 20, 0, 0, 0, 0, 0)
        assert scenario.adjustments.monthly_marketing_spend == pytest.approx(72_000.0)
        assert warnings == []

    def test_churn_adjustment_multiplies_churn(self):
        base = _base_inputs(monthly_churn=0.03)
        scenario, warnings = build_custom_scenario(base, "Test", 0, -50, 0, 0, 0, 0)
        assert scenario.adjustments.monthly_churn == pytest.approx(0.015)
        assert warnings == []

    def test_cac_adjustment_multiplies_cac(self):
        base = _base_inputs(cac=2_000.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 10, 0, 0, 0)
        assert scenario.adjustments.cac == pytest.approx(2_200.0)
        assert warnings == []

    def test_arpu_adjustment_multiplies_arpu(self):
        base = _base_inputs(monthly_arpu=300.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 5, 0, 0)
        assert scenario.adjustments.monthly_arpu == pytest.approx(315.0)
        assert warnings == []

    def test_fixed_costs_adjustment_multiplies_payroll_and_opex(self):
        base = _base_inputs(monthly_payroll=80_000.0, other_monthly_opex=20_000.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, -10, 0)
        assert scenario.adjustments.monthly_payroll == pytest.approx(72_000.0)
        assert scenario.adjustments.other_monthly_opex == pytest.approx(18_000.0)
        assert warnings == []

    def test_gross_margin_adjustment_is_additive(self):
        base = _base_inputs(gross_margin=0.70)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, 3)
        assert scenario.adjustments.gross_margin == pytest.approx(0.73)
        assert warnings == []

    def test_no_warnings_for_valid_combined_adjustments(self):
        base = _base_inputs()
        _, warnings = build_custom_scenario(base, "Test", 10, -10, 5, 5, -5, 2)
        assert warnings == []

    def test_name_is_preserved(self):
        base = _base_inputs()
        scenario, _ = build_custom_scenario(base, "My Custom", 0, 0, 0, 0, 0, 0)
        assert scenario.name == "My Custom"

    def test_blank_name_defaults_to_custom_scenario(self):
        base = _base_inputs()
        scenario, _ = build_custom_scenario(base, "   ", 0, 0, 0, 0, 0, 0)
        assert scenario.name == "Custom Scenario"

    def test_empty_name_defaults_to_custom_scenario(self):
        base = _base_inputs()
        scenario, _ = build_custom_scenario(base, "", 0, 0, 0, 0, 0, 0)
        assert scenario.name == "Custom Scenario"

    def test_returns_scenario_instance(self):
        base = _base_inputs()
        scenario, _ = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, 0)
        assert isinstance(scenario, Scenario)

    def test_returns_warnings_list(self):
        base = _base_inputs()
        _, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, 0)
        assert isinstance(warnings, list)


# ---------------------------------------------------------------------------
# build_custom_scenario — clamping / invalid assumptions
# ---------------------------------------------------------------------------


class TestBuildCustomScenarioClamping:
    def test_churn_above_100_pct_clamped_to_one(self):
        base = _base_inputs(monthly_churn=0.8)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 50, 0, 0, 0, 0)
        assert scenario.adjustments.monthly_churn == pytest.approx(1.0)
        assert len(warnings) == 1

    def test_negative_churn_clamped_to_zero(self):
        base = _base_inputs(monthly_churn=0.03)
        scenario, warnings = build_custom_scenario(base, "Test", 0, -200, 0, 0, 0, 0)
        assert scenario.adjustments.monthly_churn == pytest.approx(0.0)
        assert len(warnings) == 1

    def test_negative_cac_clamped_to_minimum(self):
        base = _base_inputs(cac=100.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, -200, 0, 0, 0)
        assert scenario.adjustments.cac == pytest.approx(0.01)
        assert len(warnings) == 1

    def test_negative_arpu_clamped_to_zero(self):
        base = _base_inputs(monthly_arpu=100.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, -200, 0, 0)
        assert scenario.adjustments.monthly_arpu == pytest.approx(0.0)
        assert len(warnings) == 1

    def test_negative_marketing_spend_clamped_to_zero(self):
        base = _base_inputs(monthly_marketing_spend=60_000.0)
        scenario, warnings = build_custom_scenario(base, "Test", -200, 0, 0, 0, 0, 0)
        assert scenario.adjustments.monthly_marketing_spend == pytest.approx(0.0)
        assert len(warnings) == 1

    def test_negative_payroll_clamped_to_zero(self):
        base = _base_inputs(monthly_payroll=80_000.0)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, -200, 0)
        assert scenario.adjustments.monthly_payroll == pytest.approx(0.0)
        assert len(warnings) >= 1

    def test_gross_margin_above_100_pct_clamped(self):
        base = _base_inputs(gross_margin=0.95)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, 10)
        assert scenario.adjustments.gross_margin == pytest.approx(1.0)
        assert len(warnings) == 1

    def test_gross_margin_below_0_clamped(self):
        base = _base_inputs(gross_margin=0.05)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 0, 0, 0, 0, -10)
        assert scenario.adjustments.gross_margin == pytest.approx(0.0)
        assert len(warnings) == 1

    def test_clamped_scenario_is_still_valid_scenario(self):
        base = _base_inputs(monthly_churn=0.9)
        scenario, warnings = build_custom_scenario(base, "Test", 0, 50, 0, 0, 0, 0)
        assert isinstance(scenario, Scenario)
        assert len(warnings) >= 1

    def test_multiple_clamps_produce_multiple_warnings(self):
        base = _base_inputs(monthly_churn=0.9, gross_margin=0.95)
        _, warnings = build_custom_scenario(base, "Test", 0, 50, 0, 0, 0, 10)
        assert len(warnings) >= 2


# ---------------------------------------------------------------------------
# Custom scenario included / excluded in compare_scenarios
# ---------------------------------------------------------------------------


class TestCustomScenarioInComparison:
    def test_custom_scenario_included_when_appended(self):
        base = get_demo_business_inputs()
        custom, _ = build_custom_scenario(base, "My Custom", 10, -5, 0, 0, 0, 0)
        scenarios = get_demo_scenarios() + [custom]
        comparison = compare_scenarios(base, scenarios)
        assert "My Custom" in list(comparison["scenario"])

    def test_custom_scenario_not_included_when_omitted(self):
        base = get_demo_business_inputs()
        comparison = compare_scenarios(base, get_demo_scenarios())
        assert "My Custom" not in list(comparison["scenario"])

    def test_comparison_has_six_rows_with_custom_scenario(self):
        base = get_demo_business_inputs()
        custom, _ = build_custom_scenario(base, "Extra", 0, 0, 0, 0, 0, 0)
        scenarios = get_demo_scenarios() + [custom]
        comparison = compare_scenarios(base, scenarios)
        assert len(comparison) == 6

    def test_comparison_has_five_rows_without_custom_scenario(self):
        base = get_demo_business_inputs()
        comparison = compare_scenarios(base, get_demo_scenarios())
        assert len(comparison) == 5

    def test_built_in_scenarios_unchanged_when_custom_added(self):
        base = get_demo_business_inputs()
        custom, _ = build_custom_scenario(base, "Extra", 0, 0, 0, 0, 0, 0)
        comparison = compare_scenarios(base, get_demo_scenarios() + [custom])
        built_in_names = list(comparison["scenario"])[:5]
        assert built_in_names == [
            "Base Case",
            "Retention Improvement",
            "Growth Push",
            "Cost Discipline",
            "Stress Case",
        ]


# ---------------------------------------------------------------------------
# CSV export with custom scenario
# ---------------------------------------------------------------------------


class TestCsvExportWithCustomScenario:
    def test_csv_contains_custom_scenario_name(self):
        base = get_demo_business_inputs()
        custom, _ = build_custom_scenario(base, "My Custom", 10, -5, 0, 0, 0, 0)
        comparison = compare_scenarios(base, get_demo_scenarios() + [custom])
        csv_text = dataframe_to_csv_bytes(comparison).decode("utf-8")
        assert "My Custom" in csv_text

    def test_csv_still_valid_without_custom_scenario(self):
        base = get_demo_business_inputs()
        comparison = compare_scenarios(base, get_demo_scenarios())
        csv_bytes = dataframe_to_csv_bytes(comparison)
        assert isinstance(csv_bytes, bytes)
        header = csv_bytes.decode("utf-8").splitlines()[0]
        assert "scenario" in header

    def test_csv_row_count_matches_six_scenarios(self):
        base = get_demo_business_inputs()
        custom, _ = build_custom_scenario(base, "Extra", 0, 0, 0, 0, 0, 0)
        comparison = compare_scenarios(base, get_demo_scenarios() + [custom])
        csv_lines = (
            dataframe_to_csv_bytes(comparison).decode("utf-8").strip().splitlines()
        )
        assert len(csv_lines) == 7  # 1 header + 6 data rows


# ---------------------------------------------------------------------------
# render_custom_scenario_controls — disabled / enabled
# ---------------------------------------------------------------------------


class TestRenderCustomScenarioControls:
    def test_returns_none_when_disabled(self):
        base = _base_inputs()
        with (
            patch("src.ui.components.st.expander", return_value=MagicMock()),
            patch("src.ui.components.st.checkbox", return_value=False),
        ):
            result = render_custom_scenario_controls(base)
        assert result is None

    def test_returns_scenario_when_enabled(self):
        base = _base_inputs()
        col1, col2 = MagicMock(), MagicMock()
        with (
            patch("src.ui.components.st.expander", return_value=MagicMock()),
            patch("src.ui.components.st.checkbox", return_value=True),
            patch("src.ui.components.st.text_input", return_value="Custom Scenario"),
            patch("src.ui.components.st.markdown"),
            patch("src.ui.components.st.columns", return_value=[col1, col2]),
            patch("src.ui.components.st.number_input", return_value=0.0),
            patch("src.ui.components.st.warning"),
        ):
            result = render_custom_scenario_controls(base)
        assert isinstance(result, Scenario)

    def test_scenario_name_matches_text_input(self):
        base = _base_inputs()
        col1, col2 = MagicMock(), MagicMock()
        with (
            patch("src.ui.components.st.expander", return_value=MagicMock()),
            patch("src.ui.components.st.checkbox", return_value=True),
            patch("src.ui.components.st.text_input", return_value="My Named Scenario"),
            patch("src.ui.components.st.markdown"),
            patch("src.ui.components.st.columns", return_value=[col1, col2]),
            patch("src.ui.components.st.number_input", return_value=0.0),
            patch("src.ui.components.st.warning"),
        ):
            result = render_custom_scenario_controls(base)
        assert result is not None
        assert result.name == "My Named Scenario"

    def test_no_warning_shown_for_valid_adjustments(self):
        base = _base_inputs()
        col1, col2 = MagicMock(), MagicMock()
        with (
            patch("src.ui.components.st.expander", return_value=MagicMock()),
            patch("src.ui.components.st.checkbox", return_value=True),
            patch("src.ui.components.st.text_input", return_value="Custom Scenario"),
            patch("src.ui.components.st.markdown"),
            patch("src.ui.components.st.columns", return_value=[col1, col2]),
            patch("src.ui.components.st.number_input", return_value=0.0),
            patch("src.ui.components.st.warning") as mock_warn,
        ):
            render_custom_scenario_controls(base)
        mock_warn.assert_not_called()
