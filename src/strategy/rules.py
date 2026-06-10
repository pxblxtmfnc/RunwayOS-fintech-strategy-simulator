"""Rule-based strategic insights for RunwayOS scenario comparisons."""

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

_MATERIALITY_THRESHOLD = 0.10


def generate_strategy_insights(comparison: pd.DataFrame) -> list[str]:
    """Return deterministic strategic insights derived from a scenario comparison.

    Analyzes the DataFrame produced by compare_scenarios and generates readable
    insights covering funding risk, cash position, customer growth, capital
    efficiency, and scenario-specific signals for Retention Improvement, Growth
    Push, and Stress Case.

    Returns an empty list when the DataFrame has no rows.
    Raises ValueError when required columns are absent.
    Does not mutate the input DataFrame.
    """
    if comparison.empty:
        return []

    missing = [c for c in REQUIRED_COLUMNS if c not in comparison.columns]
    if missing:
        raise ValueError(
            f"Comparison DataFrame is missing required columns: {missing}"
        )

    insights: list[str] = []
    base = _get_scenario_row(comparison, "Base Case")

    _add_base_case_funding_insight(base, insights)
    _add_best_cash_insight(comparison, insights)
    _add_best_customers_insight(comparison, insights)
    _add_lowest_funding_insight(comparison, insights)
    _add_retention_insight(comparison, base, insights)
    _add_growth_push_insight(comparison, base, insights)
    _add_stress_case_insight(comparison, base, insights)

    return insights


def _get_scenario_row(df: pd.DataFrame, name: str) -> pd.Series | None:
    mask = df["scenario"] == name
    return df.loc[mask].iloc[0] if mask.any() else None


def _add_base_case_funding_insight(
    base: pd.Series | None, insights: list[str]
) -> None:
    if base is None:
        return
    if base["funding_required"] > 0:
        insights.append(
            f"Base Case requires ${base['funding_required']:,.0f} in external funding "
            "before the model becomes self-sustaining."
        )
    else:
        insights.append(
            "Base Case remains fully funded across the forecast horizon — "
            "no external capital is required."
        )


def _add_best_cash_insight(df: pd.DataFrame, insights: list[str]) -> None:
    row = df.loc[df["ending_cash"].idxmax()]
    insights.append(
        f"{row['scenario']} produces the strongest cash outcome, "
        f"ending the forecast at ${row['ending_cash']:,.0f}."
    )


def _add_best_customers_insight(df: pd.DataFrame, insights: list[str]) -> None:
    row = df.loc[df["ending_customers"].idxmax()]
    insights.append(
        f"{row['scenario']} produces the strongest customer growth outcome, "
        f"ending the forecast with {int(row['ending_customers']):,} customers."
    )


def _add_lowest_funding_insight(df: pd.DataFrame, insights: list[str]) -> None:
    row = df.loc[df["funding_required"].idxmin()]
    insights.append(
        f"{row['scenario']} is the least capital-intensive scenario, "
        f"requiring ${row['funding_required']:,.0f} in external funding."
    )


def _add_retention_insight(
    df: pd.DataFrame, base: pd.Series | None, insights: list[str]
) -> None:
    retention = _get_scenario_row(df, "Retention Improvement")
    if retention is None or base is None:
        return
    lower_funding = retention["funding_required"] < base["funding_required"]
    higher_customers = retention["ending_customers"] > base["ending_customers"]
    if lower_funding or higher_customers:
        insights.append(
            "Retention Improvement is a strong strategic lever: reducing churn "
            "delivers better funding efficiency or stronger customer scale than "
            "the Base Case."
        )


def _add_growth_push_insight(
    df: pd.DataFrame, base: pd.Series | None, insights: list[str]
) -> None:
    growth = _get_scenario_row(df, "Growth Push")
    if growth is None or base is None:
        return
    higher_customers = growth["ending_customers"] > base["ending_customers"]
    runway_pressure = _has_earlier_runway_pressure(growth, base)
    higher_funding = growth["funding_required"] > base["funding_required"]
    if higher_customers and (runway_pressure or higher_funding):
        insights.append(
            "Growth Push accelerates customer acquisition but increases capital "
            "requirements or brings forward runway pressure — "
            "a growth-versus-liquidity trade-off worth monitoring."
        )


def _add_stress_case_insight(
    df: pd.DataFrame, base: pd.Series | None, insights: list[str]
) -> None:
    stress = _get_scenario_row(df, "Stress Case")
    if stress is None:
        return
    no_break_even = pd.isna(stress["sustainable_break_even_month"])
    materially_worse = _is_materially_worse_cash(stress, base)
    if no_break_even or materially_worse:
        insights.append(
            "Stress Case reveals significant downside sensitivity to higher CAC and "
            "elevated churn — the model does not reach sustainable break-even "
            "under these conditions."
        )


def _has_earlier_runway_pressure(growth: pd.Series, base: pd.Series) -> bool:
    """Return True when Growth Push runs out of cash sooner than Base Case."""
    growth_runway = growth["runway_month"]
    base_runway = base["runway_month"]
    if pd.isna(growth_runway):
        return False
    if pd.isna(base_runway):
        return True
    return int(growth_runway) < int(base_runway)


def _is_materially_worse_cash(
    stress: pd.Series, base: pd.Series | None
) -> bool:
    """Return True when Stress Case ending cash degrades more than 10% vs Base Case."""
    if base is None:
        return False
    base_cash = float(base["ending_cash"])
    stress_cash = float(stress["ending_cash"])
    threshold = abs(base_cash) * _MATERIALITY_THRESHOLD
    return stress_cash < base_cash - threshold
