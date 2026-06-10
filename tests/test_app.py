"""Tests for the RunwayOS terminal application."""

from app import _fmt_float_or_na, _fmt_month_or, _fmt_optional_currency, main
from src.data.demo import get_demo_business_inputs
from src.engine.forecast import generate_monthly_forecast
from src.engine.metrics import (
    calculate_mrr,
    calculate_runway,
    calculate_sustainable_break_even,
)

# ---------------------------------------------------------------------------
# Output content tests
# ---------------------------------------------------------------------------


def test_main_prints_title(capsys):
    main()
    assert "RunwayOS — Fintech Strategy Simulator" in capsys.readouterr().out


def test_main_includes_company_name(capsys):
    main()
    assert "NovaPay Analytics" in capsys.readouterr().out


def test_main_includes_forecast_horizon(capsys):
    main()
    assert "36 months" in capsys.readouterr().out


def test_main_includes_key_metric_labels(capsys):
    main()
    output = capsys.readouterr().out
    for label in (
        "MRR",
        "ARR",
        "Burn rate",
        "LTV",
        "Runway",
        "Funding required",
        "Cumulative revenue",
        "Cumulative operating result",
        "Sustainable break-even",
    ):
        assert label in output, f"Expected label not found in output: {label!r}"


def test_main_runway_matches_metric_function(capsys):
    inputs = get_demo_business_inputs()
    forecast = generate_monthly_forecast(inputs)
    runway = calculate_runway(forecast)

    main()
    output = capsys.readouterr().out

    if runway is None:
        assert "Exceeds forecast horizon" in output
    else:
        assert f"Month {runway}" in output


def test_main_sustainable_break_even_matches_metric_function(capsys):
    inputs = get_demo_business_inputs()
    forecast = generate_monthly_forecast(inputs)
    be = calculate_sustainable_break_even(forecast)

    main()
    output = capsys.readouterr().out

    if be is None:
        assert "Not reached" in output
    else:
        assert f"Month {be}" in output


def test_main_output_uses_existing_metric_functions(capsys):
    """MRR shown in terminal must match the value returned by calculate_mrr."""
    inputs = get_demo_business_inputs()
    forecast = generate_monthly_forecast(inputs)
    mrr_month_1 = calculate_mrr(forecast).iloc[0]  # 145_125.0 for NovaPay

    main()
    output = capsys.readouterr().out

    # Check the formatted integer portion (avoids decimal precision sensitivity)
    assert "145,125" in output
    assert mrr_month_1 == 145_125.0  # confirms the expected value hasn't drifted


# ---------------------------------------------------------------------------
# Formatting helper: _fmt_month_or
# ---------------------------------------------------------------------------


def test_fmt_month_or_returns_fallback_for_none():
    assert _fmt_month_or(None, "Exceeds forecast horizon") == "Exceeds forecast horizon"
    assert _fmt_month_or(None, "Not reached") == "Not reached"


def test_fmt_month_or_returns_month_label_for_integer():
    assert _fmt_month_or(1, "fallback") == "Month 1"
    assert _fmt_month_or(17, "fallback") == "Month 17"
    assert _fmt_month_or(36, "fallback") == "Month 36"


# ---------------------------------------------------------------------------
# Formatting helper: _fmt_float_or_na
# ---------------------------------------------------------------------------


def test_fmt_float_or_na_returns_na_for_none():
    assert _fmt_float_or_na(None) == "N/A"
    assert _fmt_float_or_na(None, " months") == "N/A"


def test_fmt_float_or_na_formats_float_with_unit():
    assert _fmt_float_or_na(40.0, " months") == "40.00 months"


def test_fmt_float_or_na_formats_float_without_unit():
    assert _fmt_float_or_na(4.68) == "4.68"


# ---------------------------------------------------------------------------
# Formatting helper: _fmt_optional_currency
# ---------------------------------------------------------------------------


def test_fmt_optional_currency_returns_na_for_none():
    assert _fmt_optional_currency(None) == "N/A"


def test_fmt_optional_currency_formats_positive_value():
    assert _fmt_optional_currency(14_040.0) == "$14,040.00"


def test_fmt_optional_currency_formats_negative_value():
    assert _fmt_optional_currency(-5_000.0) == "-$5,000.00"


# ---------------------------------------------------------------------------
# Scenario comparison section
# ---------------------------------------------------------------------------


def test_main_scenario_comparison_smoke(capsys):
    """main() must complete without raising and include the comparison section."""
    main()
    output = capsys.readouterr().out
    for expected in (
        "RunwayOS",
        "NovaPay Analytics",
        "Scenario Comparison",
        "Base Case",
        "Retention Improvement",
        "Stress Case",
    ):
        assert expected in output, f"Expected string not found in output: {expected!r}"


def test_main_strategy_insights_smoke(capsys):
    """Strategic Insights section must appear with all key scenario names."""
    main()
    output = capsys.readouterr().out
    for expected in (
        "Strategic Insights",
        "Base Case",
        "Retention Improvement",
        "Growth Push",
        "Stress Case",
    ):
        assert expected in output, f"Expected string not found in output: {expected!r}"


def test_main_strategy_memo_smoke(capsys):
    """Strategy Memo section must appear in terminal output."""
    main()
    output = capsys.readouterr().out
    assert "Strategy Memo" in output
