"""Generate static chart images from NovaPay Analytics demo data for README docs."""

import sys
from pathlib import Path

# Add the project root (parent of scripts/) to sys.path so src/ is importable.
sys.path.insert(0, str(Path(__file__).parent.parent))

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

matplotlib.use("Agg")  # non-interactive backend, no display required

from src.data.demo import get_demo_business_inputs
from src.engine.forecast import generate_monthly_forecast
from src.engine.scenarios import compare_scenarios, get_demo_scenarios

DOCS_ASSETS = Path(__file__).parent.parent / "docs" / "assets"

_BLUE = "#2563eb"
_GREEN = "#10b981"
_AMBER = "#f59e0b"
_PURPLE = "#8b5cf6"
_TEXT = "#1e293b"
_AXIS = "#64748b"

_FIG_SIZE = (9, 4.5)
_DPI = 120


def _apply_style(ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, fontsize=13, color=_TEXT, pad=10, fontweight="semibold")
    ax.set_xlabel(xlabel, fontsize=10, color=_AXIS)
    ax.set_ylabel(ylabel, fontsize=10, color=_AXIS)
    ax.tick_params(colors=_AXIS, labelsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#e2e8f0")
    ax.spines["bottom"].set_color("#e2e8f0")
    ax.set_facecolor("white")
    ax.grid(axis="y", color="#f1f5f9", linewidth=0.8)


def _dollar_formatter(value: float, _pos: int) -> str:
    if abs(value) >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"${value/1_000:.0f}K"
    return f"${value:.0f}"


def _save(fig: plt.Figure, filename: str) -> None:
    path = DOCS_ASSETS / filename
    fig.savefig(path, dpi=_DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _cash_runway(forecast) -> str:
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    ax.plot(forecast["month"], forecast["ending_cash"], color=_BLUE, linewidth=2,
            marker="o", markersize=4)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_dollar_formatter))
    _apply_style(ax, "Cash Runway", "Month", "Ending Cash ($)")
    _save(fig, "runwayos-cash-runway.png")
    return "runwayos-cash-runway.png"


def _revenue_operating_result(forecast) -> str:
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    ax.plot(forecast["month"], forecast["revenue"], color=_GREEN, linewidth=2,
            marker="o", markersize=4, label="Revenue")
    ax.plot(forecast["month"], forecast["operating_result"], color=_AMBER,
            linewidth=2, marker="o", markersize=4, linestyle="--",
            label="Operating Result")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_dollar_formatter))
    ax.legend(fontsize=9, framealpha=0)
    _apply_style(ax, "Monthly Revenue & Operating Result", "Month", "Amount ($)")
    _save(fig, "runwayos-revenue-operating-result.png")
    return "runwayos-revenue-operating-result.png"


def _customer_growth(forecast) -> str:
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    ax.plot(forecast["month"], forecast["ending_customers"], color=_PURPLE,
            linewidth=2, marker="o", markersize=4)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"{v:,.0f}"))
    _apply_style(ax, "Customer Base Growth", "Month", "Active Subscribers")
    _save(fig, "runwayos-customer-growth.png")
    return "runwayos-customer-growth.png"


def _cumulative_performance(forecast) -> str:
    cum_rev = forecast["revenue"].cumsum()
    cum_op = forecast["operating_result"].cumsum()
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    ax.plot(forecast["month"], cum_rev, color=_GREEN, linewidth=2,
            marker="o", markersize=4, label="Cumulative Revenue")
    ax.plot(forecast["month"], cum_op, color=_AMBER, linewidth=2,
            marker="o", markersize=4, linestyle="--",
            label="Cumulative Op. Result")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_dollar_formatter))
    ax.legend(fontsize=9, framealpha=0)
    _apply_style(ax, "Cumulative Revenue & Operating Result", "Month",
                 "Cumulative Amount ($)")
    _save(fig, "runwayos-cumulative-performance.png")
    return "runwayos-cumulative-performance.png"


def _scenario_ending_cash(comparison) -> str:
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    bars = ax.bar(comparison["scenario"], comparison["ending_cash"].astype(float),
                  color=_BLUE, width=0.5)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_dollar_formatter))
    ax.bar_label(bars, fmt=lambda v: _dollar_formatter(v, 0), fontsize=8,
                 color=_TEXT, padding=3)
    _apply_style(ax, "Ending Cash by Scenario", "Scenario", "Ending Cash ($)")
    ax.tick_params(axis="x", labelsize=8)
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    _save(fig, "runwayos-scenario-ending-cash.png")
    return "runwayos-scenario-ending-cash.png"


def _scenario_funding_required(comparison) -> str:
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    bars = ax.bar(comparison["scenario"],
                  comparison["funding_required"].astype(float),
                  color=_AMBER, width=0.5)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_dollar_formatter))
    ax.bar_label(bars, fmt=lambda v: _dollar_formatter(v, 0), fontsize=8,
                 color=_TEXT, padding=3)
    _apply_style(ax, "Funding Required by Scenario", "Scenario",
                 "Funding Required ($)")
    ax.tick_params(axis="x", labelsize=8)
    plt.setp(ax.get_xticklabels(), rotation=15, ha="right")
    _save(fig, "runwayos-scenario-funding-required.png")
    return "runwayos-scenario-funding-required.png"


def generate_assets() -> None:
    """Generate all README chart images from NovaPay Analytics demo data."""
    DOCS_ASSETS.mkdir(parents=True, exist_ok=True)

    inputs = get_demo_business_inputs()
    forecast = generate_monthly_forecast(inputs)
    scenarios = get_demo_scenarios()
    comparison = compare_scenarios(inputs, scenarios)

    generators = [
        lambda: _cash_runway(forecast),
        lambda: _revenue_operating_result(forecast),
        lambda: _customer_growth(forecast),
        lambda: _cumulative_performance(forecast),
        lambda: _scenario_ending_cash(comparison),
        lambda: _scenario_funding_required(comparison),
    ]

    generated = []
    for gen in generators:
        filename = gen()
        generated.append(f"  * docs/assets/{filename}")

    print("Generated README assets:\n")
    print("\n".join(generated))


if __name__ == "__main__":
    generate_assets()
