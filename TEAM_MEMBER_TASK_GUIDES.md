# Seven-member implementation and Git handoff guide

Each member works only on their assigned branch and files. Start from the agreed integration baseline; do not copy unrelated working-tree changes into another member's branch.

| Member | Branch | Owned files |
|---|---|---|
| 1 Gaweesha | `gaweesha` | `backend/app/market_insights.py`, `frontend/components/dashboard_overview.py`, integration coordination |
| 2 Lasitha | `member2-database` | `backend/app/db.py`, `backend/scripts/import_prices.py`, `backend/scripts/generate_sample_data.py`, sample data |
| 3 Chathula | `member3-forecasting` | `backend/app/forecasting.py` |
| 4 Zaid | `member4-api` | `backend/app/main.py`, `backend/app/revenue.py`, `Documents/05_API_Documentation.md` |
| 5 Thisul | `member5-frontend` | `frontend/app.py`, `frontend/components/market_charts.py`, frontend README/requirements |
| 6 Lakshitha | `member6-testing` | `backend/tests/`, `Documents/06_Testing_Documentation.md`, genuine test evidence |
| 7 Chathumini | `member7-data-processing` | `backend/app/data_preprocessing.py`, `backend/app/model_evaluation.py`, project documents |

## Workflow for each member

```powershell
git switch main
git pull origin main
git switch -c memberN-short-name
# Edit only owned files
git status --short
git add <owned-files>
git commit -m "Member N: <short task summary>"
git push -u origin memberN-short-name
```

Open a pull request from that branch into `main`. Request review and resolve conflicts before merging. Do not merge directly to `main`.

## Integration order

1. Member 2 database contract and Member 3/7 forecasting-preprocessing contracts.
2. Member 4 API contract and revenue calculations.
3. Member 1 market-insights contract.
4. Member 5 frontend integration.
5. Member 6 automated/manual QA.
6. Member 1 lead review, conflict resolution and end-to-end verification.

## Before each PR

```powershell
python -m compileall backend/app frontend
cd backend
python -m pytest -v
```

A passing local test run is not a substitute for PR review or manual browser testing. Add only genuine test results and screenshots.


## Important shared-baseline rule

All members must clone/use the same GitHub repository and branch from the latest `main`. A member pack is only a guide or file handoff, not a separate repository. Never copy over another member's in-progress files. Before staging, inspect `git status --short` and stage only owned paths. The team lead merges reviewed pull requests into `main`.

Member 1 already has an existing `gaweesha` branch in the team's working repository; continue using that branch rather than creating a duplicate branch name.
