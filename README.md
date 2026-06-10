# RunwayOS

A portfolio-quality fintech strategy simulator for subscription-based businesses.

RunwayOS helps founders and strategy teams analyze the financial sustainability of a fintech,
forecast monthly performance, compare strategic scenarios, identify risks and opportunities,
and generate actionable recommendations.

## Project status

**Phase 1 — Terminal forecast summary.** Core financial model is complete (business inputs, monthly forecast engine, metric calculations). A terminal summary is available via `python app.py`.

## Setup

### Create and activate the virtual environment

```bash
python -m venv .venv
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Running the terminal summary

```bash
python app.py
```

Loads the NovaPay Analytics demo scenario and prints a forecast summary including
monthly results, unit economics, runway, break-even, and cumulative financials.

## Running tests

```bash
python -m pytest
```

## Linting

```bash
python -m ruff check .
```

To auto-fix issues:

```bash
python -m ruff check --fix .
```
