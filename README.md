# Govi Mithuru – Vegetable Market Price Forecasting and Intelligent Selling Decision Support

Govi Mithuru is a Python application intended to help Sri Lankan vegetable farmers review historical wholesale prices, view 1–7 day price forecasts and compare estimated net selling proceeds across markets.

> **Data notice:** `backend/data/sample_prices.csv` contains synthetic demonstration data. It is not HARTI or Department of Agriculture data. Forecasts and selling recommendations are estimates, not guaranteed prices or profits.

## Repository structure

- `backend/` – FastAPI API, SQLite database access, forecasting, market insights, scripts and automated tests.
- `frontend/` – Streamlit farmer dashboard and reusable UI components.
- `Documents/` – Approved proposal, WBS, SRS, ER diagram, API documentation, testing documentation and project-management evidence.

## Requirements

- Python 3.10 or newer.
- Windows PowerShell, macOS or Linux.
- Internet access during the initial dependency installation.

## Setup and run

Create and activate one virtual environment from the repository root.

**Windows PowerShell**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m pip install -r frontend/requirements.txt
```

If PowerShell blocks local activation scripts, run this in the current terminal only, then activate again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
python -m pip install -r frontend/requirements.txt
```

### Start the backend

From the repository root, in terminal 1:

```powershell
# Windows PowerShell
$env:PYTHONPATH = "$PWD\backend"
python -m uvicorn app.main:app --app-dir backend --reload
```

```bash
# macOS / Linux
PYTHONPATH=backend python -m uvicorn app.main:app --app-dir backend --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

### Start the frontend

In terminal 2, from the repository root with the same virtual environment activated:

```powershell
# Windows PowerShell
python -m streamlit run frontend/app.py
```

```bash
# macOS / Linux
python -m streamlit run frontend/app.py
```

The dashboard normally opens at `http://localhost:8501`. If the backend runs elsewhere, set `BACKEND_URL` to its base URL before starting Streamlit.

### Database and sample data

The backend uses SQLite. The default database is created under `backend/data/` when the database is initialized. To generate the bundled synthetic sample CSV again, run:

```powershell
python backend/scripts/generate_sample_data.py
```

To import the sample CSV from the repository root:

```powershell
$env:PYTHONPATH = "$PWD\backend"
python backend/scripts/import_prices.py backend/data/sample_prices.csv
```

Sample data is for demonstration only. Use real datasets only when the team has permission to use them.

## Run automated tests

From the repository root:

```powershell
python -m pytest backend/tests -v
```

Or from `backend/`:

```powershell
python -m pytest -v
```

Record the actual output and environment in `Documents/06_Testing_Documentation.docx`. Do not claim tests passed unless they were run.

## Configuration

| Variable | Purpose |
|---|---|
| `DB_PATH` | Optional SQLite database file path. |
| `ADMIN_KEY` | Administrator import key. Set a strong non-default value outside source control. CSV import is disabled when it is unset. |
| `BACKEND_URL` | Backend base URL used by the Streamlit frontend; defaults to `http://localhost:8000`. |

Never commit secrets, virtual environments, caches or local runtime database files.

## GitHub submission

The submission guidelines permit frontend and backend code in a single repository. This repository contains both, with project documents under `Documents/`. Submit the main repository URL and ensure the evaluation team has access. Replace/add the actual GitHub URL in the submission form; do not leave placeholder URLs in the submitted materials.

## Team allocation

| No. | Member | Responsibility |
|---|---|---|
| 1 | Gaweesha Bhagyajith Kumarathunga | System integration and intelligent selling recommendations |
| 2 | Lasitha Prabashwara | Database and historical price data management |
| 3 | Chathula Godage | Machine learning and 1–7 day price forecasting |
| 4 | Zaid | Backend API and selling-proceeds calculations |
| 5 | Thisul Dilmith | Streamlit frontend and farmer user experience |
| 6 | Lakshitha Buhanayake | Software testing and quality assurance |
| 7 | Czhathumini Hansika | Data preprocessing, model evaluation and project documentation |

Confirm the official spelling of each member's name against the team's approved records before final submission.

## Further documentation

- Backend setup: `backend/README.md`
- Frontend setup: `frontend/README.md`
- API reference: `Documents/05_API_Documentation.docx`
- Testing instructions: `Documents/06_Testing_Documentation.docx`
- Seven-member Git workflow: `TEAM_MEMBER_TASK_GUIDES.md`


## Submission documents

All submission documentation is stored in [`Documents/`](Documents/). Start with [`Documents/00_Submission_Checklist.docx`](Documents/00_Submission_Checklist.docx), which maps the files to the final-submission guidelines. The mandatory implemented database ER diagram is [`Documents/04_ER_Diagram.docx`](Documents/04_ER_Diagram.docx); original report diagrams are retained in [`Documents/diagrams/`](Documents/diagrams/).
| No. | Name |
|---|---|
| 1 | Gaweesha Bhagyajith Kumarathunga |
| 2 | Lasitha Prabashwara |
| 3 | Chathumini Hansika |
| 4 | Thisul Dilmith |
| 5 | Chathula Godage |
| 6 | Lakshitha Buhanayake |
| 7 | M.T.S Amaan |

**Main GitHub repository:** https://github.com/Kumarathunga2003/govi-mithuru

Frontend and backend are maintained in this single repository, as permitted by the submission guidelines.
