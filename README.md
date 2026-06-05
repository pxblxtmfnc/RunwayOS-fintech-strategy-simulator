# RunwayOS

A portfolio-quality fintech strategy simulator for subscription-based businesses.

RunwayOS helps founders and strategy teams analyze the financial sustainability of a fintech,
forecast monthly performance, compare strategic scenarios, identify risks and opportunities,
and generate actionable recommendations.

## Project status

**Phase 0 — Repository foundation.** Core package structure is in place. No business logic or UI has been implemented yet.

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
