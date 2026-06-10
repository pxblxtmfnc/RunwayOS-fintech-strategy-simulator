"""Unit tests for the strategy memo module."""

import pandas as pd
import pytest

from src.data.demo import get_demo_business_inputs
from src.engine.scenarios import compare_scenarios, get_demo_scenarios
from src.strategy.memo import (
    REQUIRED_COLUMNS,
    _fmt_currency,
    _fmt_month,
    generate_strategy_memo,
)
from src.strategy.rules import generate_strategy_insights

_SECTION_HEADINGS = [
    "Executive Summary",
    "Scenario Takeaways",
    "Strategic Priorities",
    "Key Risks",
]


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


def _make_full_comparison() -> pd.DataFrame:
    return _make_df(
        _make_row(
            "Base Case",
            funding_required=100_000.0,
            ending_cash=200_000.0,
            ending_customers=300.0,
        ),
        _make_row(
            "Retention Improvement",
            funding_required=50_000.0,
            ending_cash=300_000.0,
            ending_customers=400.0,
        ),
        _make_row(
            "Growth Push",
            funding_required=200_000.0,
            ending_cash=150_000.0,
            ending_customers=500.0,
        ),
        _make_row(
            "Cost Discipline",
            funding_required=0.0,
            ending_cash=450_000.0,
            ending_customers=280.0,
        ),
        _make_row(
            "Stress Case",
            funding_required=300_000.0,
            ending_cash=50_000.0,
            ending_customers=200.0,
        ),
    )


# ---------------------------------------------------------------------------
# Empty comparison
# ---------------------------------------------------------------------------


def test_empty_comparison_returns_short_memo():
    df = pd.DataFrame(columns=REQUIRED_COLUMNS)
    memo = generate_strategy_memo("Acme Corp", df, [])
    assert isinstance(memo, str)
    assert len(memo) > 0
    for heading in ["Scenario Takeaways", "Strategic Priorities", "Key Risks"]:
        assert heading not in memo, f"Empty memo should not contain: {heading}"


def test_empty_comparison_mentions_company_name():
    df = pd.DataFrame(columns=REQUIRED_COLUMNS)
    memo = generate_strategy_memo("Acme Corp", df, [])
    assert "Acme Corp" in memo


def test_empty_comparison_explains_no_scenarios():
    df = pd.DataFrame(columns=REQUIRED_COLUMNS)
    memo = generate_strategy_memo("Acme Corp", df, [])
    lower = memo.lower()
    assert (
        "no scenarios" in lower
        or "not available" in lower
        or "no scenario" in lower
    )


# ---------------------------------------------------------------------------
# Missing required columns
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("missing_col", REQUIRED_COLUMNS)
def test_missing_required_column_raises_value_error(missing_col):
    row = _make_row()
    del row[missing_col]
    df = pd.DataFrame([row])
    with pytest.raises(ValueError, match=missing_col):
        generate_strategy_memo("Acme", df, [])


# ---------------------------------------------------------------------------
# Section headings
# ---------------------------------------------------------------------------


def test_memo_includes_all_required_section_headings():
    df = _make_full_comparison()
    insights = generate_strategy_insights(df)
    memo = generate_strategy_memo("Acme Corp", df, insights)
    for heading in _SECTION_HEADINGS:
        assert heading in memo, f"Missing section: {heading}"


# ---------------------------------------------------------------------------
# Company name
# ---------------------------------------------------------------------------


def test_memo_includes_company_name():
    df = _make_full_comparison()
    memo = generate_strategy_memo("NovaPay Analytics", df, [])
    assert "NovaPay Analytics" in memo


# ---------------------------------------------------------------------------
# Scenario names when present
# ---------------------------------------------------------------------------


def test_memo_includes_base_case_when_present():
    df = _make_df(_make_row("Base Case"))
    memo = generate_strategy_memo("Acme", df, [])
    assert "Base Case" in memo


def test_memo_includes_retention_improvement_when_present():
    df = _make_full_comparison()
    memo = generate_strategy_memo("Acme", df, [])
    assert "Retention Improvement" in memo


def test_memo_includes_growth_push_when_present():
    df = _make_full_comparison()
    memo = generate_strategy_memo("Acme", df, [])
    assert "Growth Push" in memo


def test_memo_includes_cost_discipline_when_present():
    df = _make_full_comparison()
    memo = generate_strategy_memo("Acme", df, [])
    assert "Cost Discipline" in memo


def test_memo_includes_stress_case_when_present():
    df = _make_full_comparison()
    memo = generate_strategy_memo("Acme", df, [])
    assert "Stress Case" in memo


def test_memo_does_not_mention_absent_scenario():
    df = _make_df(_make_row("Base Case"))
    memo = generate_strategy_memo("Acme", df, [])
    assert "Growth Push" not in memo
    assert "Stress Case" not in memo


# ---------------------------------------------------------------------------
# Immutability
# ---------------------------------------------------------------------------


def test_does_not_mutate_comparison_dataframe():
    df = _make_full_comparison()
    before = df.copy(deep=True)
    generate_strategy_memo("Acme", df, [])
    pd.testing.assert_frame_equal(df, before)


def test_does_not_mutate_insights_list():
    df = _make_full_comparison()
    insights = ["Insight one.", "Insight two."]
    before = insights.copy()
    generate_strategy_memo("Acme", df, insights)
    assert insights == before


# ---------------------------------------------------------------------------
# NovaPay demo — integration
# ---------------------------------------------------------------------------


def test_novapay_demo_memo_includes_all_sections():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    memo = generate_strategy_memo(base.company_name, comparison, insights)
    for heading in _SECTION_HEADINGS:
        assert heading in memo, f"Missing section: {heading}"


def test_novapay_demo_memo_includes_company_name():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    memo = generate_strategy_memo(base.company_name, comparison, insights)
    assert base.company_name in memo


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def test_fmt_currency_positive():
    assert _fmt_currency(1234.0) == "$1,234"


def test_fmt_currency_zero():
    assert _fmt_currency(0.0) == "$0"


def test_fmt_currency_negative_sign_before_symbol():
    assert _fmt_currency(-1234.0) == "-$1,234"
    assert not _fmt_currency(-1234.0).startswith("$-")


def test_fmt_month_none_runway_returns_exceeds_horizon():
    assert _fmt_month(None, "Exceeds horizon") == "Exceeds horizon"


def test_fmt_month_nan_runway_returns_exceeds_horizon():
    assert _fmt_month(float("nan"), "Exceeds horizon") == "Exceeds horizon"


def test_fmt_month_none_break_even_returns_not_reached():
    assert _fmt_month(None, "Not reached") == "Not reached"


def test_fmt_month_finite_value():
    assert _fmt_month(6) == "Month 6"


# ---------------------------------------------------------------------------
# Scenario takeaways formatting
# ---------------------------------------------------------------------------


def test_scenario_takeaways_uses_exceeds_horizon_for_missing_runway():
    df = _make_df(_make_row("Base Case", runway_month=None))
    memo = generate_strategy_memo("Acme", df, [])
    assert "Exceeds horizon" in memo


def test_scenario_takeaways_uses_not_reached_for_missing_break_even():
    df = _make_df(_make_row("Base Case", sustainable_break_even_month=None))
    memo = generate_strategy_memo("Acme", df, [])
    assert "Not reached" in memo


def test_scenario_takeaways_negative_cash_formats_correctly():
    df = _make_df(_make_row("Base Case", ending_cash=-50_000.0))
    memo = generate_strategy_memo("Acme", df, [])
    assert "-$50,000" in memo
    assert "$-50,000" not in memo


def test_novapay_demo_memo_mentions_all_named_scenarios():
    base = get_demo_business_inputs()
    comparison = compare_scenarios(base, get_demo_scenarios())
    insights = generate_strategy_insights(comparison)
    memo = generate_strategy_memo(base.company_name, comparison, insights)
    for name in [
        "Base Case",
        "Retention Improvement",
        "Growth Push",
        "Cost Discipline",
        "Stress Case",
    ]:
        assert name in memo, f"Memo missing scenario: {name}"
