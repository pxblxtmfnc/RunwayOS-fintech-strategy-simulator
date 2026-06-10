"""Plotly chart creation functions for RunwayOS."""

import pandas as pd
import plotly.graph_objects as go

_LAYOUT_DEFAULTS = dict(
    template="plotly_white",
    margin=dict(l=48, r=24, t=48, b=40),
    font=dict(family="Inter, system-ui, sans-serif", size=12, color="#1e293b"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def cash_runway_chart(forecast: pd.DataFrame) -> go.Figure:
    """Line chart of ending cash over forecast months."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=forecast["ending_cash"],
            mode="lines+markers",
            name="Ending Cash",
            line=dict(color="#2563eb", width=2),
            marker=dict(size=5),
        )
    )
    fig.update_layout(
        title=dict(text="Cash Runway", font=dict(size=15, color="#0f172a")),
        xaxis_title="Month",
        yaxis_title="Ending Cash ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        **_LAYOUT_DEFAULTS,
    )
    return fig


def revenue_and_operating_result_chart(forecast: pd.DataFrame) -> go.Figure:
    """Line chart of revenue and operating result over forecast months."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=forecast["revenue"],
            mode="lines+markers",
            name="Revenue",
            line=dict(color="#10b981", width=2),
            marker=dict(size=5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=forecast["operating_result"],
            mode="lines+markers",
            name="Operating Result",
            line=dict(color="#f59e0b", width=2, dash="dot"),
            marker=dict(size=5),
        )
    )
    fig.update_layout(
        title=dict(
            text="Monthly Revenue & Operating Result",
            font=dict(size=15, color="#0f172a"),
        ),
        xaxis_title="Month",
        yaxis_title="Amount ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        **_LAYOUT_DEFAULTS,
    )
    return fig


def customer_growth_chart(forecast: pd.DataFrame) -> go.Figure:
    """Line chart of ending customers over forecast months."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=forecast["ending_customers"],
            mode="lines+markers",
            name="Customers",
            line=dict(color="#8b5cf6", width=2),
            marker=dict(size=5),
        )
    )
    fig.update_layout(
        title=dict(text="Customer Base Growth", font=dict(size=15, color="#0f172a")),
        xaxis_title="Month",
        yaxis_title="Active Subscribers",
        yaxis_tickformat=",",
        **_LAYOUT_DEFAULTS,
    )
    return fig


def build_cumulative_performance_chart(forecast: pd.DataFrame) -> go.Figure:
    """Line chart of cumulative revenue and cumulative operating result."""
    cumulative_revenue = forecast["revenue"].cumsum()
    cumulative_operating_result = forecast["operating_result"].cumsum()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=cumulative_revenue,
            mode="lines+markers",
            name="Cumulative Revenue",
            line=dict(color="#10b981", width=2),
            marker=dict(size=5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=forecast["month"],
            y=cumulative_operating_result,
            mode="lines+markers",
            name="Cumulative Op. Result",
            line=dict(color="#f59e0b", width=2, dash="dot"),
            marker=dict(size=5),
        )
    )
    fig.update_layout(
        title=dict(
            text="Cumulative Revenue & Operating Result",
            font=dict(size=15, color="#0f172a"),
        ),
        xaxis_title="Month",
        yaxis_title="Cumulative Amount ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        **_LAYOUT_DEFAULTS,
    )
    return fig


def scenario_ending_cash_chart(comparison: pd.DataFrame) -> go.Figure:
    """Bar chart comparing ending cash across scenarios."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=comparison["scenario"],
            y=comparison["ending_cash"].astype(float),
            name="Ending Cash",
            marker_color="#2563eb",
        )
    )
    fig.update_layout(
        title=dict(text="Ending Cash by Scenario", font=dict(size=15, color="#0f172a")),
        xaxis_title="Scenario",
        yaxis_title="Ending Cash ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        showlegend=False,
        **_LAYOUT_DEFAULTS,
    )
    return fig


def scenario_funding_required_chart(comparison: pd.DataFrame) -> go.Figure:
    """Bar chart comparing funding required across scenarios."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=comparison["scenario"],
            y=comparison["funding_required"].astype(float),
            name="Funding Required",
            marker_color="#f59e0b",
        )
    )
    fig.update_layout(
        title=dict(
            text="Funding Required by Scenario", font=dict(size=15, color="#0f172a")
        ),
        xaxis_title="Scenario",
        yaxis_title="Funding Required ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",",
        showlegend=False,
        **_LAYOUT_DEFAULTS,
    )
    return fig
