"""Scenario engine for RunwayOS — defines, applies, and compares financial scenarios."""

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.models import BusinessInputs
from src.engine.forecast import generate_monthly_forecast
from src.engine.metrics import (
    calculate_cac_payback_period,
    calculate_cumulative_operating_result,
    calculate_cumulative_revenue,
    calculate_funding_required,
    calculate_ltv,
    calculate_ltv_to_cac,
    calculate_runway,
    calculate_sustainable_break_even,
)

COMPARISON_COLUMNS = [
    "scenario",
    "description",
    "runway_month",
    "sustainable_break_even_month",
    "funding_required",
    "ending_cash",
    "ending_customers",
    "cumulative_revenue",
    "cumulative_operating_result",
    "ltv",
    "ltv_to_cac",
    "cac_payback_period",
]


class ScenarioAdjustments(BaseModel):
    """Optional overrides for adjustable business inputs in a scenario."""

    model_config = ConfigDict(extra="forbid")

    monthly_churn: float | None = Field(default=None, ge=0, le=1)
    cac: float | None = Field(default=None, gt=0)
    monthly_marketing_spend: float | None = Field(default=None, ge=0)
    monthly_arpu: float | None = Field(default=None, ge=0)
    gross_margin: float | None = Field(default=None, ge=0, le=1)
    monthly_payroll: float | None = Field(default=None, ge=0)
    other_monthly_opex: float | None = Field(default=None, ge=0)


class Scenario(BaseModel):
    """A named scenario pairing a description with a set of input adjustments."""

    model_config = ConfigDict(extra="forbid")

    name: str
    description: str
    adjustments: ScenarioAdjustments

    @field_validator("name", "description", mode="before")
    @classmethod
    def strip_and_require_nonempty(cls, value: str) -> str:
        """Trim whitespace and reject blank strings."""
        stripped = str(value).strip()
        if not stripped:
            raise ValueError("cannot be empty or whitespace only")
        return stripped


def apply_scenario(base_inputs: BusinessInputs, scenario: Scenario) -> BusinessInputs:
    """Return a new BusinessInputs with scenario adjustments applied over base_inputs.

    Fixed fields (company_name, starting_cash, starting_customers, projection_months)
    are always preserved unchanged. Only non-None adjustment fields are overridden.
    """
    data = base_inputs.model_dump()
    overrides = scenario.adjustments.model_dump(exclude_none=True)
    data.update(overrides)
    return BusinessInputs(**data)


def get_demo_scenarios() -> list[Scenario]:
    """Return the five built-in NovaPay Analytics demo scenarios as new instances."""
    return [
        Scenario(
            name="Base Case",
            description="Current NovaPay assumptions.",
            adjustments=ScenarioAdjustments(),
        ),
        Scenario(
            name="Retention Improvement",
            description="Lower churn through better onboarding and customer success.",
            adjustments=ScenarioAdjustments(monthly_churn=0.015),
        ),
        Scenario(
            name="Growth Push",
            description=(
                "Higher marketing investment to accelerate customer acquisition."
            ),
            adjustments=ScenarioAdjustments(monthly_marketing_spend=130_000.0),
        ),
        Scenario(
            name="Cost Discipline",
            description="Reduced payroll and operating expenses.",
            adjustments=ScenarioAdjustments(
                monthly_payroll=110_000.0,
                other_monthly_opex=25_000.0,
            ),
        ),
        Scenario(
            name="Stress Case",
            description="Higher CAC and churn pressure.",
            adjustments=ScenarioAdjustments(monthly_churn=0.04, cac=4_000.0),
        ),
    ]


def generate_scenario_forecast(
    base_inputs: BusinessInputs,
    scenario: Scenario,
) -> pd.DataFrame:
    """Apply scenario to base_inputs and return the resulting monthly forecast."""
    adjusted = apply_scenario(base_inputs, scenario)
    return generate_monthly_forecast(adjusted)


def compare_scenarios(
    base_inputs: BusinessInputs,
    scenarios: list[Scenario],
) -> pd.DataFrame:
    """Return a DataFrame with one row per scenario and key comparison metrics.

    Columns follow COMPARISON_COLUMNS order. Metrics that depend on inputs
    (ltv, ltv_to_cac, cac_payback_period) use the scenario-adjusted inputs.
    Returns an empty DataFrame with the expected columns when scenarios is empty.
    """
    if not scenarios:
        return pd.DataFrame(columns=COMPARISON_COLUMNS)

    rows: list[dict] = []
    for scenario in scenarios:
        adjusted = apply_scenario(base_inputs, scenario)
        forecast = generate_monthly_forecast(adjusted)

        rows.append(
            {
                "scenario": scenario.name,
                "description": scenario.description,
                "runway_month": calculate_runway(forecast),
                "sustainable_break_even_month": (
                    calculate_sustainable_break_even(forecast)
                ),
                "funding_required": calculate_funding_required(forecast),
                "ending_cash": float(forecast["ending_cash"].iloc[-1]),
                "ending_customers": float(forecast["ending_customers"].iloc[-1]),
                "cumulative_revenue": float(
                    calculate_cumulative_revenue(forecast).iloc[-1]
                ),
                "cumulative_operating_result": float(
                    calculate_cumulative_operating_result(forecast).iloc[-1]
                ),
                "ltv": calculate_ltv(adjusted),
                "ltv_to_cac": calculate_ltv_to_cac(adjusted),
                "cac_payback_period": calculate_cac_payback_period(adjusted),
            }
        )

    return pd.DataFrame(rows, columns=COMPARISON_COLUMNS)
