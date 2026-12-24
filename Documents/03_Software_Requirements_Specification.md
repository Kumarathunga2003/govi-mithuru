# Software Requirements Specification (SRS)

**Project:** Govi Mithuru – Vegetable Market Price Forecasting and Intelligent Selling Decision Support System  
**Status:** Implementation-aligned SRS prepared for the project submission. The team should review and approve this baseline before final hand-in.

## 1. Introduction and purpose

Govi Mithuru is a decision-support application intended to help Sri Lankan vegetable farmers review historical wholesale prices, view short-horizon price forecasts and compare estimated net selling proceeds across selected markets. The application presents estimates to support decisions; it does not guarantee market prices, sales or profits.

## 2. Scope

The current implementation supports:
- Vegetables: tomato, carrot and beans.
- Markets: Dambulla, Peliyagoda (displayed to farmers as Peliyagoda/Manning) and Nuwara Eliya.
- Historical daily price storage and retrieval using SQLite.
- Forecast horizons of 1–7 days using a naive baseline, Random Forest and Gradient Boosting.
- Estimated gross and net proceeds using user-entered harvest quantity and market-specific transport costs.
- Administrator-controlled CSV price imports.

Functionality is limited by the records available in the database. Missing market/vegetable/date data must not be presented as observed or forecast data.

## 3. User roles and permissions

| Role | Permissions |
|---|---|
| Farmer / dashboard user | View available vegetables and markets, inspect observed historical prices, request forecasts, enter harvest quantity and transport costs, and view estimated market comparisons. |
| Administrator | Perform the farmer/dashboard functions and import price CSV files when a valid administrator key is configured. |
| Project developer / evaluator | Run the application, inspect API documentation and execute tests using the repository instructions. This is a project/deployment role, not a separate authenticated application role. |

The current application does not implement individual farmer accounts or role-based user registration. Administrator import is protected by the configured `ADMIN_KEY`; importing is disabled when the key is not configured.

## 4. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | The system shall expose a health endpoint so the frontend/operator can check backend availability. |
| FR-02 | The system shall list supported vegetables and markets available in the database. |
| FR-03 | The system shall return observed historical prices for a selected vegetable and market, clearly distinguished from forecasts. |
| FR-04 | The system shall produce price forecasts for a selected supported model and a horizon from 1 through 7 days, when sufficient historical data exists. |
| FR-05 | The system shall use past-only lag and rolling features and chronological holdout evaluation to avoid future-data leakage. |
| FR-06 | The system shall report MAE and RMSE, and MAPE only where actual prices are positive. |
| FR-07 | The system shall accept harvest quantity and market-specific transport costs and calculate estimated gross proceeds as quantity × predicted price. |
| FR-08 | The system shall calculate estimated net proceeds as gross proceeds − transport cost and rank the supplied markets by net proceeds. |
| FR-09 | The system shall show the recommended market, forecast price, estimated net proceeds, income difference against the second-best available market and an advisory disclaimer. |
| FR-10 | The system shall validate CSV headers, dates, supported vegetables/markets and finite non-negative prices before importing records. |
| FR-11 | The system shall require a valid configured administrator key for API CSV imports. |
| FR-12 | The system shall communicate understandable errors when inputs are invalid, data is missing or the backend is unavailable. |

## 5. Non-functional requirements

- **Correctness:** revenue arithmetic must follow the documented gross/net formulas and be covered by tests.
- **Data integrity:** SQLite foreign keys and the unique date/vegetable/market key must be maintained.
- **Leakage prevention:** forecasting features and validation must not use future observations.
- **Usability:** the dashboard should present observed data separately from forecasts and make units (LKR/kg and LKR) clear.
- **Transparency:** forecasts and market recommendations must be labelled estimates; synthetic sample data must not be represented as official HARTI data.
- **Maintainability:** backend, frontend, database, forecasting, evaluation and reusable UI components should remain separated into their existing modules.
- **Security:** secrets must be supplied through environment configuration and excluded from source control.
- **Portability:** setup and run instructions must identify Python dependencies and backend/frontend startup steps.

## 6. Data model

The SQLite schema currently contains:
- `vegetables(id, name)` with `id` as primary key and `name` unique/not null.
- `markets(id, name)` with `id` as primary key and `name` unique/not null.
- `market_prices(id, price_date, vegetable_id, market_id, price_lkr_per_kg)` with `id` as primary key, foreign keys to vegetables and markets, and a unique constraint on `(price_date, vegetable_id, market_id)`.

See `04_er_diagram.png` (and the editable `.dot` and `.svg` versions) for the implemented SQLite entity relationships. The authoritative schema is currently defined in `backend/app/db.py` as the `SCHEMA` SQL string; there is no separate `schema.sql` file in this codebase. The original report diagrams are retained under `diagrams/` for design context; dashed entities in those figures are proposed rather than implemented.

## 7. Constraints and assumptions

- Only the three listed vegetables and three listed markets are in the current project scope.
- Forecasting requires sufficient historical data for the selected vegetable and market.
- The bundled sample CSV is synthetic demonstration data, not official market data.
- Forecasts assume historical patterns provide useful but imperfect information about future prices.
- Selling comparisons assume the supplied quantity can be sold at the selected forecast price; actual demand, quality, spoilage, handling, market access and other costs can change outcomes.
- The application does not execute trades, arrange transport or guarantee buyers or prices.
- Real data may only be imported when the team has appropriate permission to use it.

## 8. Acceptance and verification

Verify the requirements using the automated tests under `backend/tests/`, the manual Streamlit checklist in `06_Testing_Documentation.md`, and an end-to-end check of the frontend against the running backend. Record only results actually observed in the test environment.
