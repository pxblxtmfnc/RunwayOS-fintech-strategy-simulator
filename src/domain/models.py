"""Domain model for validated business inputs."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BusinessInputs(BaseModel):
    """Validated inputs for a subscription-based fintech financial model."""

    model_config = ConfigDict(extra="forbid")

    company_name: str
    starting_cash: float = Field(ge=0)
    starting_customers: int = Field(ge=0)
    monthly_arpu: float = Field(ge=0)
    monthly_churn: float = Field(ge=0, le=1)
    cac: float = Field(gt=0)
    monthly_marketing_spend: float = Field(ge=0)
    gross_margin: float = Field(ge=0, le=1)
    monthly_payroll: float = Field(ge=0)
    other_monthly_opex: float = Field(ge=0)
    projection_months: int = Field(gt=0)

    @field_validator("company_name", mode="before")
    @classmethod
    def strip_and_require_nonempty(cls, value: str) -> str:
        """Trim whitespace and reject blank names."""
        stripped = str(value).strip()
        if not stripped:
            raise ValueError("company_name cannot be empty or whitespace only")
        return stripped
