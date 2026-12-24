# Govi Mithuru — Submission Documents

This folder contains the documents and evidence supporting the final project submission. Start with `00_Submission_Checklist.md` for a mapping to the lecturer's requirements.

## Required documents

| Guideline requirement | File(s) | Contents |
|---|---|---|
| Approved Project Proposal | `01_Approved_Project_Proposal.pdf` and `01_Approved_Project_Proposal_Source.docx` | Original proposal supplied by the team. Confirm final approval/sign-off before submission. |
| Work Breakdown Structure | `02_Work_Breakdown_Structure.md` | Work packages, owners, eight-week plan, milestones and dependencies. |
| Software Requirements Specification | `03_Software_Requirements_Specification.md` | Purpose, scope, functional/non-functional requirements, roles, constraints and assumptions. |
| Database ER Diagram | `04_er_diagram.png`, `.svg`, `.dot` | ER diagram of the implemented SQLite schema. |
| API Documentation | `05_API_Documentation.md` | API endpoint reference, parameters, payloads, security and errors. |

## Additional project evidence

- `Govi_Mithuru_Diploma_Project_Report.pdf` — 31-page project report supplied by the team.
- `06_Testing_Documentation.md` — automated test coverage, archive verification and manual browser checklist.
- `06a_pytest_output.txt` — exact output from the 50-test run against this archive.
- `07_Project_Management_Evidence.md` — team allocation and templates for genuine PR/contribution evidence.
- `diagrams/` — original Figure 5.1 (report page 18) and Figure 5.2 (report page 19), extracted from the report.

## Which ER diagram should be submitted?

The mandatory implementation ER diagram is `04_er_diagram.png`. It matches the three SQLite tables actually created by `backend/app/db.py`: `vegetables`, `markets` and `market_prices`. The report's Figures 5.1 and 5.2 are included as supporting design diagrams; dashed entities/relationships in those figures are proposed and are not all implemented in SQLite.

## Before submission

Read `00_Submission_Checklist.md`. In particular, reconcile the report's 65-test claim with the 50 tests in the packaged source, confirm the final approved proposal, resolve the Member 4 name discrepancy, and add only genuine browser/PR evidence.
