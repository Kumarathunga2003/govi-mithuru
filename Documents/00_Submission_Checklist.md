# Final Submission Checklist — Govi Mithuru

This checklist maps the project files to the supplied final-submission guidelines. Check every item against the actual GitHub `main` branch before handing in.

## Phase 01 — Source code

- [x] Complete frontend source: `frontend/` (Streamlit application, reusable components, dependency file and README).
- [x] Complete backend source: `backend/` (FastAPI application, SQLite access/schema, forecasting, revenue/market insights, scripts, tests, dependency file and README).
- [x] Root setup/run instructions: `../README.md`.
- [x] Frontend and backend are maintained in one repository, which the guideline explicitly permits.
- [ ] Confirm the GitHub repository is public or otherwise accessible to the evaluation team.
- [ ] Confirm the GitHub `main` branch contains this exact project and `Documents/` folder.

**Main repository:** https://github.com/Kumarathunga2003/govi-mithuru

Because frontend and backend are in one repository, provide the same repository link for both source-code locations and the main project link. There are no separate frontend/backend repositories in this submission.

## Phase 02 — Project documentation

- [x] Approved-proposal file supplied by the team: `01_Approved_Project_Proposal.pdf` (editable source also included). Confirm it is the final approved copy and carries any required approval evidence.
- [x] Work Breakdown Structure: `02_Work_Breakdown_Structure.md` (activities, owners, weeks, phases, milestones and dependencies).
- [x] Software Requirements Specification: `03_Software_Requirements_Specification.md` (purpose, scope, functional/non-functional requirements, roles, constraints and assumptions).
- [x] Implemented database ER diagram: `04_er_diagram.png`, with editable `.dot` and `.svg` sources. It represents the SQLite schema actually defined in `backend/app/db.py`.
- [x] Original report diagrams: `diagrams/` contains report Figure 5.1 (page 18) and Figure 5.2 (page 19). Dashed elements are proposed, not implemented database tables.
- [x] API documentation: `05_API_Documentation.md` (endpoint list, parameters, request formats, response fields, authentication, errors and limitations).
- [x] Testing documentation and exact backend test output: `06_Testing_Documentation.md` and `06a_pytest_output.txt`.
- [x] Project report: `Govi_Mithuru_Diploma_Project_Report.pdf`.
- [ ] Complete project-management evidence with actual PR links, merge commits, dates, reviews and genuine screenshots/logs in `07_Project_Management_Evidence.md`.

## Items requiring team confirmation before final hand-in

1. **Proposal approval:** the supplied proposal PDF is included as received. Confirm that it is the final approved proposal, not merely the initial proposal draft.
2. **Team-member naming:** the report names M.T.S Amaan for the API/revenue work; the current task guide names Zaid for Member 4. Confirm the official member name and make it consistent across the proposal, report, WBS, README and contribution evidence.
3. **Test-count reconciliation:** the report states 65 automated backend tests, while the code snapshot in this ZIP contains 50 tests and the fresh archive run passed 50. Confirm which exact source revision is final and update the report/evidence so counts match.
4. **Browser and model evidence:** the report describes six browser checks and references `Documents/evidence/model_metrics.csv`, a browser log and screenshots. Those supporting evidence files are not present in this archive. Add the actual files from the team if they exist; otherwise correct the report so it does not claim missing evidence.
5. **Data statement:** the bundled CSV is synthetic. Do not describe it as official HARTI data.
6. **GitHub release:** verify `main` contains the final code and all files under `Documents/`, then open the repository while signed out to confirm evaluator access.

Do not remove these confirmation items by guessing. They identify the few details that cannot be verified from the supplied source files alone.
