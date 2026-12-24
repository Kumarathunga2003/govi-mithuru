# Work Breakdown Structure (WBS)

**Project:** Govi Mithuru – Vegetable Market Price Forecasting and Intelligent Selling Decision Support System  
**Planning period:** Eight project weeks. Calendar dates should be added from the team's actual approved schedule.

## Work packages and ownership

| WBS | Week | Activity / work package | Owner | Deliverable / acceptance evidence |
|---|---:|---|---|---|
| 1.1 | 1 | Define the selling problem, objectives, scope and exclusions | Gaweesha | Agreed problem and scope baseline |
| 1.2 | 1–2 | Trace proposal needs to user actions and acceptance checks | Chathumini | Requirements baseline / SRS |
| 2.1 | 2 | Assess price-data availability and define CSV fields | Lasitha | Import specification |
| 2.2 | 2 | Check dates, duplicates, gaps and sample coverage | Chathumini | Prepared sample dataset and data-quality notes |
| 3.1 | 3 | Build lagged inputs and past-only rolling features | Chathumini | Past-only feature pipeline |
| 3.2 | 3 | Implement naive, Random Forest and Gradient Boosting forecasting | Chathula | Three forecasting methods |
| 4.1 | 4 | Reserve recent dates and evaluate each model chronologically | Chathumini | Model metrics for crop/market series |
| 4.2 | 4 | Evaluate recursive forecast horizons | Chathula | Horizon error estimates |
| 5.1 | 5 | Implement SQLite tables, CSV validation/import and lookup queries | Lasitha | Database and import/retrieval functions |
| 5.2 | 5 | Connect data, forecast and import routes | Member 4 – API owner | FastAPI service and API contract |
| 5.3 | 5 | Build selectors, charts and CSV upload workflow | Thisul | Streamlit dashboard |
| 6.1 | 6 | Calculate gross/net proceeds and validate selling inputs | Member 4 – API owner | Selling-comparison endpoint |
| 6.2 | 6 | Rank markets and show the runner-up advantage | Gaweesha | Integrated market recommendation |
| 7.1 | 7 | Test dates, imports, metrics, revenue and error cases | Lakshitha | Automated test suite and test record |
| 7.2 | 7 | Exercise dashboard workflows and record genuine findings | Thisul and Lakshitha | Browser test record/screenshots |
| 8.1 | 8 | Reconcile proposal, WBS, SRS, ER diagram, API and implementation | Chathumini with team | Consistent submission documentation |
| 8.2 | 8 | Review pull requests, demonstrate the system and check repository access | Gaweesha and team | Reviewed release and accessible GitHub repository |

## Phases and milestones

| Phase | Weeks | Milestone / exit condition |
|---|---|---|
| Project definition | 1 | Problem, scope, objectives and proposal baseline agreed |
| Data preparation | 2 | Sample data and import format prepared and checked |
| Forecasting development | 3–4 | Three forecasting methods implemented and evaluated chronologically |
| Core application development | 5–6 | Database, API, dashboard and selling comparison integrated |
| Verification | 7 | Automated tests and manual dashboard checks recorded |
| Release and submission | 8 | Reviewed `main` branch, source code and Documents folder ready for evaluator access |

## Dependencies and integration

- Database tables, supported values and CSV format must be agreed before API and dashboard integration.
- Forecasting and preprocessing owners must agree on feature, date and evaluation contracts.
- API request/response fields must be agreed with the selling-insights and frontend owners.
- QA tests the integrated application after the relevant pull requests are merged into the shared `main` branch.

## Record-keeping note

This WBS records the eight-week work plan described in the project report. Add actual calendar dates, completion status and evidence links from the team's records. Do not invent meeting dates, approvals or individual contributions. **Member 4's name must be reconciled before submission:** the project report names M.T.S Amaan, while the task guide currently names Zaid. Use the correct official team member name consistently in the final proposal, report, WBS, README and contribution evidence.
