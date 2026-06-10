# RunwayOS

**A fintech strategy simulator for subscription-based businesses.**

[Live Demo](https://runwayos.streamlit.app/) · [Deployment Guide](docs/deployment.md)

RunwayOS models the financial trajectory of a subscription fintech — forecasting monthly performance, comparing strategic scenarios, surfacing risks and opportunities, and generating a structured strategy memo. It is designed as a portfolio-quality tool for founders, strategy teams, and venture professionals who want to reason rigorously about unit economics and runway.

> **Disclaimer:** RunwayOS is an educational simulation tool. It does not constitute financial advice.

---

## What it does

RunwayOS takes a set of business inputs — starting cash, customer base, ARPU, churn, CAC, marketing spend, gross margin, and operating costs — and produces:

- A **monthly forecast** covering revenue, operating result, cash position, and customer growth.
- **Unit economics** including LTV, CAC payback period, and LTV:CAC ratio.
- **Runway and break-even analysis** with explicit month-by-month tracking.
- **Scenario comparison** across conservative, base, aggressive, and survival configurations, plus a fully configurable custom scenario.
- A **strategy memo** with rule-based recommendations grounded in the forecast results.
- **CSV exports** for further analysis.

The Streamlit dashboard surfaces all of this interactively, with real-time controls for adjusting assumptions and immediately seeing the downstream financial impact.

---

## Why deterministic simulation matters

Every number in RunwayOS is produced by explicit, deterministic business logic — no LLMs, no machine learning, no black-box inference. Each month's result is derived from the previous month's ending cash and customer count using a transparent calculation chain.

This matters because:

- The simulation is **auditable**: every output can be traced to a formula and a business assumption.
- Scenario comparisons are **controlled**: only the variables you change differ between runs.
- The model behaves **predictably under stress**: churn spikes, marketing cuts, and margin compression produce coherent, inspectable results.

---

## NovaPay Analytics — the demo scenario

The built-in demo uses **NovaPay Analytics**, a fictional B2B fintech offering subscription-based financial data tooling.

NovaPay's parameters are calibrated to represent a realistic early-stage SaaS/fintech:

| Parameter | Value |
|---|---|
| Starting cash | $500,000 |
| Starting customers | 120 |
| Monthly ARPU | $149 |
| Monthly churn | 3.5% |
| Customer acquisition cost | $420 |
| Monthly marketing spend | $18,000 |
| Gross margin | 72% |
| Monthly payroll | $45,000 |
| Other monthly opex | $8,500 |
| Projection horizon | 24 months |

NovaPay is used throughout the README charts and as the default scenario in the Streamlit app.

---

## Product visuals

Charts generated from the NovaPay Analytics demo data.

![Cash runway](docs/assets/runwayos-cash-runway.png)

![Revenue vs operating result](docs/assets/runwayos-revenue-operating-result.png)

![Customer growth](docs/assets/runwayos-customer-growth.png)

![Cumulative performance](docs/assets/runwayos-cumulative-performance.png)

![Scenario ending cash](docs/assets/runwayos-scenario-ending-cash.png)

![Scenario funding required](docs/assets/runwayos-scenario-funding-required.png)

Additional full-dashboard screenshots can be added from the running Streamlit app.

---

## Setup

**Create and activate the virtual environment:**

```bash
python -m venv .venv
```

Windows (PowerShell):
```powershell
.venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
source .venv/bin/activate
```

**Install dependencies:**

```bash
pip install -r requirements.txt
```

---

## Running the app

**Streamlit dashboard (full interactive UI):**

```bash
streamlit run streamlit_app.py
```

Opens at `http://localhost:8501`. Adjust business inputs in the sidebar, explore the forecast and scenario tabs, and download CSV exports from the dashboard.

**Terminal summary:**

```bash
python app.py
```

Prints the NovaPay Analytics forecast to the terminal — monthly results, unit economics, runway, break-even, and cumulative financials.

---

## Deployment

RunwayOS is deployed on Streamlit Community Cloud and can be accessed here:

https://runwayos.streamlit.app/

To deploy your own instance, see [docs/deployment.md](docs/deployment.md) for the full deployment guide, post-deployment checklist, and troubleshooting notes.

---

## Regenerating README assets

The chart images embedded above are generated programmatically from NovaPay demo data. To regenerate them:

```bash
python scripts/generate_readme_assets.py
```

Outputs six PNG files to `docs/assets/`. No browser or display required — charts are rendered with Matplotlib.

---

## Repository quality

| Check | Status |
|---|---|
| Test suite | 392 tests passing (pytest) |
| Linting | Clean (Ruff) |
| Financial logic | Deterministic, no LLMs |
| External APIs | None |
| Database | None |
| Authentication | None |
| Dependencies | Minimal (see `requirements.txt`) |

Run tests:
```bash
python -m pytest
```

Run linter:
```bash
python -m ruff check .
```

---

## Portfolio relevance

RunwayOS demonstrates the ability to connect business reasoning, financial modelling, product thinking, and Python implementation in a single coherent project.

**Relevant for roles in:**

- Fintech strategy and product
- Startup finance and venture building
- Strategy & operations
- Founder's associate / chief of staff
- Corporate development and M&A
- Technical product management

**Skills demonstrated:**

- Financial model design: unit economics, cohort-based churn, runway, break-even
- Scenario analysis: parameterised runs, controlled comparisons, sensitivity reasoning
- Python engineering: typed models, validated inputs, separated business and presentation layers, full test coverage
- Product thinking: translating financial logic into an actionable, interactive tool
- Data communication: chart design, strategy memo generation, CSV exports

The project is intentionally self-contained — no external services, no AI-assisted outputs — so every result is directly attributable to the model's logic and the operator's assumptions.
