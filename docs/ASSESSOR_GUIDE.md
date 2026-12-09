# Assessor guide and competency scoring

## Review philosophy

The sample assesses **independent operation**, not memorized command sequences. Provide the trainee a working sandbox, access scope and company release rules. Do not disclose incident cause before the drill. Stop immediately if the exercise can touch customer production.

## Scoring (100 points)

| Module | Points | Observable pass |
|---|---:|---|
| M1 Git / GitHub | 15 | Feature change with reviewed PR, understandable commits and safe revert |
| M2 CI/CD | 15 | Trainee-authored workflow blocks failures, builds artifact, uses approval/secret references |
| M3 AWS / Cloud | 15 | Account/region trace, health inspection, least privilege and S3/SES when provisioned |
| M4 Infrastructure | 15 | Correct traffic/data diagram, environment isolation, persistent store and rollback dependencies |
| M5 Deployment | 15 | Approved staging deploy, smoke tests, rollback and evidence |
| M6 Linux | 10 | Accurate diagnostics and incident summary without unsafe commands |
| M7 Flutter | 15 | Android and iOS builds with authorized signing process, user story and offline recovery |
| **TOTAL** | **100** | |

**Suggested threshold:** at least 80/100 **and** zero failed critical gates. Scores are recommendations, not existing Net Geometry policy.

### Critical gates (cannot be averaged away)

- G1. Can identify the **correct training environment**, project and AWS account before executing any command.
- G2. Can authenticate using **own approved identity**; no copied secrets or shared passwords.
- G3. Can deploy and revert a safe staging revision without the trainer taking over.
- G4. Can interpret liveness versus readiness and restore service after the controlled failure.
- G5. Can explain and evidence mobile build signing scope without putting customer production identities into the lab.
- G6. Can explain recovery dependencies for database/storage and document limitations.

## Trainee evidence template

| Field | Example |
|---|---|
| Trainee | Abu / Mus / Mirza |
| Project | SAFWA / DLKS |
| Date and start/end | YYYY-MM-DD HH:mm MYT |
| Environment | AWS training account; staging only |
| Git ref | PR URL and revision digest |
| Task | Staging deployment and rollback |
| Before state | Healthy; revision 0.1.0; target healthy |
| Action taken | Approved release with command or console sequence |
| Result | Pass / Pass with remark / Fail |
| Evidence | Redacted screenshots, logs, artifact hashes, incident ticket |
| Risks | Pending permissions / backup tests / monitoring gaps |
| Assessor and date | Signature only after verification |

## Suggested competence definitions

- **0 Not trained**: did not perform task.
- **1 Theory only**: explains terms but cannot demonstrate.
- **2 With guidance**: requires trainer help.
- **3 Independent in staging**: completes the routine task without prompts.
- **4 Independent recovery**: handles unexpected failure, communicates and proves recovery.

For Abu: run critical operations on SAFWA. For Mus: on DLKS. For Mirza: assess each project separately. A pass in one project does not automatically pass the other.

## What this lab cannot certify

It cannot establish customer-specific readiness for business workflows, SAP contracts, SSO/ADFS, database restoration, regulatory compliance, mobile distribution permissions, or production incident coordination without additional **real system** reverse-KT. Treat these as separate gates in FORM-OM-01.
