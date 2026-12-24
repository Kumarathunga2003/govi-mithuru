# Testing and Verification Documentation

## 1. Automated backend test coverage

The backend test suite is in `backend/tests/`. It covers:

- API health, catalogues, price history, forecast and evaluation routes;
- administrator import authentication, CSV validation and error responses;
- SQLite initialization, import, invalid rows, duplicate-key upserts and retrieval;
- past-only forecasting features, chronological evaluation, forecast horizons and validation;
- market-insight ranking, ties, aliases, missing markets and invalid inputs; and
- gross/net revenue calculations and invalid selling inputs.

Run from the repository root:

```powershell
python -m pytest backend/tests -v
```

Or from `backend/`:

```powershell
python -m pytest -v
```

## 2. Archive verification performed for this ZIP

The following checks were run against the project files packaged in this archive:

| Check | Command | Result |
|---|---|---|
| Backend automated tests | `python -m pytest -q` from `backend/` | **50 passed** |
| Python syntax compilation | `python -m compileall -q backend/app backend/scripts frontend` | Passed |
| ER diagram source/render | `dot -Tpng Documents/04_er_diagram.dot -o Documents/04_er_diagram.png` | PNG present and readable |
| ZIP integrity | `zipfile.testzip()` | Passed |

**Verification environment:** Linux x86-64, Python 3.13.5, pytest 9.0.0. This archive check does not replace rerunning the tests on the team's target Windows/VS Code environment.

The exact automated test output is recorded in `06a_pytest_output.txt`.

## 3. Manual frontend/browser test checklist

The archive build did not independently execute a browser-based Streamlit test. Complete this checklist on the team's target environment and record the actual tester, date, operating system, browser and results. Capture genuine screenshots only after performing each action.

1. Start the API and confirm `http://127.0.0.1:8000/health` returns `{"status":"ok"}`.
2. Start Streamlit and confirm the dashboard opens.
3. Confirm vegetable and market selectors show available database values.
4. Confirm the history tab displays observed prices with dates and LKR/kg units.
5. Run 1-day and 7-day forecasts and confirm estimate labels/disclaimers are visible.
6. Compare at least two markets with different transport costs; hand-check gross and net calculations.
7. Test missing history and unavailable API behaviour; confirm understandable messages appear.
8. Test CSV import with an invalid key (must be refused) and an authorised key (must report processed rows).

## 4. Submission evidence cautions

The supplied project report records 65 automated tests and six browser checks. The code snapshot in this ZIP currently contains 50 backend tests, and this ZIP verification run confirms 50 passed. Reconcile this difference with the exact final GitHub `main` branch before submission. Do not present the report's 65-test result as the result for this archive unless the matching 65-test source version and output are included. Likewise, add browser screenshots/logs only if the team has actually performed those checks.
