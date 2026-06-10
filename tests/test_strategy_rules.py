"""Unit tests for the strategy rules module."""

import pandas as pd
import pytest

from src.data.demo import get_demo_business_inputs
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.strategy.rules import REQUIRED_COLUMNS, generate_strategy_insights

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_REQUIRED = REQUIRED_COLUMNS


def _make_row(
    scenario: str = "Base Case",
    runway_month=None,
    sustainable_break_even_month=None,
    funding_required: float = 0.0,
    ending_cash: float = 500_000.0,
    ending_customers: float = 400.0,
    ltv_to_cac: float = 3.0,
) -> dict:
    return {
        "scenario": scenario,
        "runway_month": runway_month,
        "sustainable_break_even_month": sustainable_break_even_month,
        "funding_required": funding_required,
        "ending_cash": ending_cash,
        "ending_customers": ending_customers,
        "ltv_to_cac": ltv_to_cac,
    }


def _make_df(*rows: dict) -> pd.DataFrame:
    return pd.DataFrame(list(rows))


# ---------------------------------------------------------------------------
# Empty comparison
# ---------------------------------------------------------------------------


def test_empty_comparison_returns_empty_list():
    df = pd.DataFrame(columns=_REQUIRED)
    assert generate_strategy_insights(df) == []


def test_empty_dataframe_no_rows_returns_empty_list():
    df = _make_df(_make_row())
    empty = df.iloc[0:0]
    assert generate_strategy_insights(empty) == []


# ---------------------------------------------------------------------------
# Missing required columns
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("missing_col", _REQUIRED)
def test_missing_required_column_raises_value_error(missing_col):
    row = _make_row()
    del row[missing_col]
    df = pd.DataFrame([row])
    with pytest.raises(ValueError, match=missing_col):
        generate_strategy_insights(df)


def test_missing_column_error_names_all_missing_columns():
    excluded = {"funding_required", "ending_cash"}
    row = {k: v for k, v in _make_row().items() if k not in excluded}
    df = pd.DataFrame([row])
    with pytest.raises(ValueError) as exc_info:
        generate_strategy_insights(df)
    msg = str(exc_info.value)
    assert "funding_required" in msg
    assert "ending_cash" in msg


# ---------------------------------------------------------------------------
# Immutability
# ---------------------------------------------------------------------------


def test_does_not_mutate_input_dataframe():
    df = _make_df(
        _make_row("Base Case", funding_required=100_000.0, ending_cash=200_000.0),
        _make_row("Other", funding_required=0.0, ending_cash=300_000.0),
    )
    before = df.copy(deep=True)
    generate_strategy_insights(df)
    pd.testing.assert_frame_equal(df, before)


# ---------------------------------------------------------------------------
# Base Case funding risk
# ---------------------------------------------------------------------------


def test_base_case_with_positive_funding_required_produces_risk_insight():
    df = _make_df(_make_row("Base Case", funding_required=250_000.0))
    insights = generate_strategy_insights(df)
    combined = " ".join(insights)
    assert "Base Case" in combined
    assert "250,000" in combined
    assert "external funding" in combined.lower()


def test_base_case_with_zero_funding_required_produces_positive_insight():
    df = _make_df(_make_row("Base Case", funding_required=0.0))
    insights = generate_strategy_insights(df)
    combined = " ".join(insights)
    assert "Base Case" in combined
    assert "funded" in combined.lower() or "no external capital" in combined.lower()


def test_no_base_case_skips_funding_insight():
    df = _make_df(_make_row("Only Scenario"))
    insights = generate_strategy_insights(df)
    assert not any("Base Case" in i for i in insights)


# ---------------------------------------------------------------------------
# Best ending cash
# ---------------------------------------------------------------------------


def test_best_ending_cash_scenario_is_identified():
    df = _make_df(
        _make_row("Alpha", ending_cash=100_000.0),
        _make_row("Beta", ending_cash=800_000.0),
        _make_row("Gamma", ending_cash=400_000.0),
    )
    insights = generate_strategy_insights(df)
    cash_insight = next(i for i in insights if "800,000" in i)
    assert "Beta" in cash_insight


def test_best_ending_cash_includes_amount():
    df = _make_df(
        _make_row("Scenario A", ending_cash=1_200_000.0),
        _make_row("Scenario B", ending_cash=300_000.0),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "1,200,000" in combined


# ---------------------------------------------------------------------------
# Best customer scale
# ---------------------------------------------------------------------------


def test_best_ending_customers_scenario_is_identified():
    df = _make_df(
        _make_row("Alpha", ending_customers=200.0),
        _make_row("Beta", ending_customers=900.0),
        _make_row("Gamma", ending_customers=500.0),
    )
    insights = generate_strategy_insights(df)
    customer_insight = next(i for i in insights if "900" in i)
    assert "Beta" in customer_insight


def test_best_ending_customers_includes_count():
    df = _make_df(
        _make_row("Scenario A", ending_customers=1_500.0),
        _make_row("Scenario B", ending_customers=300.0),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "1,500" in combined


# ---------------------------------------------------------------------------
# Lowest funding requirement
# ---------------------------------------------------------------------------


def test_lowest_funding_scenario_is_identified():
    df = _make_df(
        _make_row("Alpha", funding_required=500_000.0),
        _make_row("Beta", funding_required=0.0),
        _make_row("Gamma", funding_required=200_000.0),
    )
    insights = generate_strategy_insights(df)
    funding_insight = next(i for i in insights if "capital-intensive" in i.lower())
    assert "Beta" in funding_insight


def test_lowest_funding_insight_names_amount():
    df = _make_df(
        _make_row("Cheap", funding_required=50_000.0),
        _make_row("Expensive", funding_required=400_000.0),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "50,000" in combined


# ---------------------------------------------------------------------------
# Retention Improvement
# ---------------------------------------------------------------------------


def test_retention_improvement_insight_when_lower_funding_than_base():
    df = _make_df(
        _make_row("Base Case", funding_required=200_000.0, ending_customers=400.0),
        _make_row(
            "Retention Improvement",
            funding_required=50_000.0,
            ending_customers=400.0,
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Retention Improvement" in combined
    assert "lever" in combined.lower() or "retention" in combined.lower()


def test_retention_improvement_insight_when_higher_customers_than_base():
    df = _make_df(
        _make_row("Base Case", funding_required=100_000.0, ending_customers=400.0),
        _make_row(
            "Retention Improvement",
            funding_required=100_000.0,
            ending_customers=600.0,
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Retention Improvement" in combined


def test_retention_improvement_no_insight_when_worse_than_base():
    df = _make_df(
        _make_row("Base Case", funding_required=50_000.0, ending_customers=600.0),
        _make_row(
            "Retention Improvement",
            funding_required=100_000.0,
            ending_customers=400.0,
        ),
    )
    insights = generate_strategy_insights(df)
    retention_insights = [i for i in insights if "lever" in i.lower()]
    assert len(retention_insights) == 0


def test_retention_improvement_no_insight_when_no_base_case():
    df = _make_df(
        _make_row(
            "Retention Improvement",
            funding_required=50_000.0,
            ending_customers=600.0,
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "lever" not in combined.lower()


# ---------------------------------------------------------------------------
# Growth Push
# ---------------------------------------------------------------------------


def test_growth_push_insight_when_higher_customers_and_higher_funding():
    df = _make_df(
        _make_row("Base Case", funding_required=100_000.0, ending_customers=400.0),
        _make_row(
            "Growth Push",
            funding_required=300_000.0,
            ending_customers=700.0,
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Growth Push" in combined
    assert "trade-off" in combined.lower() or "liquidity" in combined.lower()


def test_growth_push_insight_when_higher_customers_and_earlier_runway():
    df = _make_df(
        _make_row(
            "Base Case",
            funding_required=0.0,
            ending_customers=400.0,
            runway_month=None,
        ),
        _make_row(
            "Growth Push",
            funding_required=0.0,
            ending_customers=700.0,
            runway_month=18,
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Growth Push" in combined
    assert "trade-off" in combined.lower() or "liquidity" in combined.lower()


def test_growth_push_no_insight_when_same_or_fewer_customers():
    df = _make_df(
        _make_row("Base Case", funding_required=100_000.0, ending_customers=700.0),
        _make_row("Growth Push", funding_required=300_000.0, ending_customers=400.0),
    )
    insights = generate_strategy_insights(df)
    assert not any("trade-off" in i.lower() for i in insights)


def test_growth_push_no_insight_when_no_base_case():
    df = _make_df(
        _make_row("Growth Push", funding_required=200_000.0, ending_customers=700.0),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "trade-off" not in combined.lower()


# ---------------------------------------------------------------------------
# Stress Case
# ---------------------------------------------------------------------------


def test_stress_case_insight_when_no_break_even():
    df = _make_df(
        _make_row("Base Case", sustainable_break_even_month=15),
        _make_row("Stress Case", sustainable_break_even_month=None),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Stress Case" in combined
    assert "break-even" in combined.lower() or "downside" in combined.lower()


def test_stress_case_insight_when_materially_worse_cash_than_base():
    df = _make_df(
        _make_row(
            "Base Case",
            sustainable_break_even_month=10,
            ending_cash=1_000_000.0,
        ),
        _make_row(
            "Stress Case",
            sustainable_break_even_month=10,
            ending_cash=500_000.0,  # 50% worse — exceeds 10% threshold
        ),
    )
    combined = " ".join(generate_strategy_insights(df))
    assert "Stress Case" in combined


def test_stress_case_no_insight_when_break_even_reached_and_cash_similar():
    df = _make_df(
        _make_row(
            "Base Case",
            sustainable_break_even_month=10,
            ending_cash=1_000_000.0,
        ),
        _make_row(
            "Stress Case",
            sustainable_break_even_month=12,
            ending_cash=950_000.0,  # only 5% worse — below threshold
        ),
    )
    insights = generate_strategy_insights(df)
    assert not any("Stress Case" in i and "downside" in i.lower() for i in insights)


# ---------------------------------------------------------------------------
# NovaPay demo — integration
# ---------------------------------------------------------------------------


def test_novapay_demo_produces_multiple_insights():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert len(insights) >= 4


def test_novapay_demo_references_base_case():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert any("Base Case" in i for i in insights)


def test_novapay_demo_references_retention_improvement():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert any("Retention Improvement" in i for i in insights)


def test_novapay_demo_references_growth_push():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert any("Growth Push" in i for i in insights)


def test_novapay_demo_references_stress_case():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert any("Stress Case" in i for i in insights)


def test_novapay_demo_returns_list_of_strings():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    assert isinstance(insights, list)
    assert all(isinstance(i, str) for i in insights)


def test_novapay_demo_returns_new_list_each_call():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    first = generate_strategy_insights(comparison)
    second = generate_strategy_insights(comparison)
    assert first is not second
    assert first == second
