# RunwayOS — Claude Development Instructions

## Project overview

RunwayOS is a portfolio-quality fintech strategy simulator.

The application helps founders and strategy teams:

* Analyze the financial sustainability of a subscription-based fintech.
* Forecast monthly financial performance.
* Compare strategic scenarios.
* Identify financial risks and opportunities.
* Generate actionable strategic recommendations.

The application should be developed incrementally. Do not attempt to build the entire application at once.

## Technology stack

Use:

* Python 3.14
* Pandas
* NumPy
* Pydantic
* Pytest
* Ruff

Streamlit and Plotly must only be introduced during the UI phase.

Do not introduce:

* External APIs
* Databases
* LLM integrations
* Machine learning
* Authentication
* Unrequested third-party services

## Engineering principles

* Separate business logic from the user interface.
* Use type hints.
* Use descriptive names.
* Add docstrings to public functions.
* Keep functions small and testable.
* Avoid duplicated logic.
* Validate all business inputs.
* Handle division by zero and relevant edge cases.
* Prefer simple, readable code over unnecessary abstractions.
* Do not build features outside the requested phase.
* Do not alter existing working behavior without explaining why.
* Do not introduce dependencies unless they are necessary.

## Development workflow

Before making changes:

1. Inspect the existing repository.
2. Briefly explain what you are going to implement.
3. Identify relevant assumptions.
4. Avoid unnecessary complexity.
5. Only implement the currently requested task.

After completing a task:

1. Run the relevant tests.
2. Run Ruff.
3. Explain what was implemented.
4. List all files created or modified.
5. Explain how the implementation can be verified.
6. Stop and wait for the next instruction.

## Financial model context

RunwayOS models a subscription-based fintech over a monthly forecast horizon.

Core business inputs include:

* Company name
* Starting cash
* Starting customers
* Monthly ARPU
* Monthly churn
* CAC
* Monthly marketing spend
* Gross margin
* Monthly payroll
* Other monthly operating expenses
* Projection months

The financial model must ensure that:

* Each month uses the previous month's ending customers and ending cash.
* Customers never become negative.
* Division by zero is handled safely.
* Invalid business inputs are rejected.
* Financial calculations remain separate from presentation logic.

## MVP boundaries

The initial MVP must not include:

* Taxes
* Debt
* Working capital
* Advanced accounting
* PDF exports
* Multiple customer segments
* Transaction-based revenue
* Features outside the currently requested phase
