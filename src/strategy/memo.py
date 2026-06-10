"""Rule-based strategy memo generation for RunwayOS."""

import pandas as pd

REQUIRED_COLUMNS = [
    "scenario",
    "runway_month",
    "sustainable_break_even_month",
    "funding_required",
    "ending_cash",
    "ending_customers",
    "ltv_to_cac",
]

_KNOWN_SCENARIOS = [
    "Base Case",
    "Retention Improvement",
    "Growth Push",
    "Cost Discipline",
    "Stress Case",
]

_RISK_INDICATORS = ("trade-off", "downside", "sensitivity")

_DIVIDER = "-" * 60


def generate_strategy_memo(
    company_name: str,
    comparison: pd.DataFrame,
    insights: list[str],
) -> str:
    """Generate a deterministic rule-based strategy memo.

    Returns a multi-section plain-text memo covering Executive Summary,
    Scenario Takeaways, Strategic Priorities, and Key Risks.

    Raises ValueError if required comparison columns are missing.
    Returns a short memo when comparison is empty.
    Does not mutate inputs.
    """
    if comparison.empty:
        return _empty_memo(company_name)

    missing = [c for c in REQUIRED_COLUMNS if c not in comparison.columns]
    if missing:
        raise ValueError(
            f"Comparison DataFrame is missing required columns: {missing}"
        )

    sections = [
        _memo_header(company_name),
        _executive_summary(company_name, comparison),
        _scenario_takeaways(comparison),
        _strategic_priorities(insights),
        _key_risks(insights),
    ]
    return "\n".join(sections)


def _empty_memo(company_name: str) -> str:
    lines = [
        f"Strategy Memo — {company_name}",
        "=" * 60,
        "",
        "No scenarios are available for analysis.",
        "",
        "To generate a full strategy memo, provide a populated scenario",
        "comparison DataFrame with at least one scenario row.",
    ]
    return "\n".join(lines)


def _memo_header(company_name: str) -> str:
    return f"Strategy Memo — {company_name}\n{'=' * 60}\n"


def _executive_summary(company_name: str, df: pd.DataFrame) -> str:
    lines = ["Executive Summary", _DIVIDER]

    scenario_count = len(df)
    lines.append(
        f"This memo summarizes the strategic outlook for {company_name} "
        f"across {scenario_count} scenario{'s' if scenario_count != 1 else ''}."
    )

    base = _get_row(df, "Base Case")
    if base is not None:
        funding = float(base["funding_required"])
        cash = float(base["ending_cash"])
        if funding > 0:
            lines.append(
                f"The Base Case requires {_fmt_currency(funding)} in external funding "
                f"and ends the forecast with {_fmt_currency(cash)} in cash."
            )
        else:
            lines.append(
                f"The Base Case is self-sustaining with no external funding required, "
                f"ending the forecast at {_fmt_currency(cash)} in cash."
            )

    best_cash_row = df.loc[df["ending_cash"].idxmax()]
    lines.append(
        f"{best_cash_row['scenario']} delivers the strongest cash outcome "
        f"at {_fmt_currency(float(best_cash_row['ending_cash']))}."
    )

    lines.append("")
    return "\n".join(lines)


def _scenario_takeaways(df: pd.DataFrame) -> str:
    lines = ["Scenario Takeaways", _DIVIDER]

    present_known = [s for s in _KNOWN_SCENARIOS if _get_row(df, s) is not None]
    extras = [s for s in df["scenario"] if s not in _KNOWN_SCENARIOS]

    for name in present_known + list(extras):
        row = _get_row(df, name)
        if row is None:
            continue
        cash = _fmt_currency(float(row["ending_cash"]))
        funding = _fmt_currency(float(row["funding_required"]))
        runway = _fmt_month(row["runway_month"], "Exceeds horizon")
        break_even = _fmt_month(row["sustainable_break_even_month"], "Not reached")
        lines.append(f"  {name}")
        lines.append(f"    Ending cash:      {cash}")
        lines.append(f"    Ending customers: {int(float(row['ending_customers'])):,}")
        lines.append(f"    Funding required: {funding}")
        lines.append(f"    Runway:           {runway}")
        lines.append(f"    Break-even:       {break_even}")
        lines.append(f"    LTV/CAC:          {_fmt_ratio(row['ltv_to_cac'])}")
        lines.append("")

    return "\n".join(lines)


def _strategic_priorities(insights: list[str]) -> str:
    lines = ["Strategic Priorities", _DIVIDER]

    priorities = [i for i in insights if not _is_risk(i)]
    if priorities:
        for p in priorities:
            lines.append(f"  - {p}")
    else:
        lines.append(
            "  No specific strategic priorities identified from current scenarios."
        )

    lines.append("")
    return "\n".join(lines)


def _key_risks(insights: list[str]) -> str:
    lines = ["Key Risks", _DIVIDER]

    risks = [i for i in insights if _is_risk(i)]
    if risks:
        for r in risks:
            lines.append(f"  - {r}")
    else:
        lines.append("  No material risks identified from current scenario analysis.")

    lines.append("")
    return "\n".join(lines)


def _is_risk(insight: str) -> bool:
    """Return True when an insight describes a risk rather than an opportunity."""
    text = insight.lower()
    if any(kw in text for kw in _RISK_INDICATORS):
        return True
    # "Base Case requires $X" (positive funding needed) vs "requiring $0"
    if " requires $" in text:
        return True
    return False


def _get_row(df: pd.DataFrame, name: str) -> pd.Series | None:
    mask = df["scenario"] == name
    return df.loc[mask].iloc[0] if mask.any() else None


def _fmt_currency(value: float) -> str:
    """Return '$x,xxx' or '-$x,xxx' (sign before symbol) for negative values."""
    if value < 0:
        return f"-${abs(value):,.0f}"
    return f"${value:,.0f}"


def _fmt_month(value: object, fallback: str = "N/A") -> str:
    """Return 'Month N' for a finite number, or fallback for None/NaN."""
    if value is None:
        return fallback
    try:
        f = float(value)  # type: ignore[arg-type]
        if f != f:  # NaN check
            return fallback
        return f"Month {int(f)}"
    except (TypeError, ValueError):
        return fallback


def _fmt_ratio(value: object) -> str:
    """Return 'X.XXx' for a finite number, or 'N/A' for None/NaN."""
    if value is None:
        return "N/A"
    try:
        f = float(value)  # type: ignore[arg-type]
        if f != f:  # NaN check
            return "N/A"
        return f"{f:.2f}x"
    except (TypeError, ValueError):
        return "N/A"
