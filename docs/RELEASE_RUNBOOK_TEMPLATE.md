# Deployment and rollback runbook: to be completed by trainee

## Change details

- Project: [SAFWA or DLKS]
- Training environment/account: [approved label only]
- Change ticket: [reference]
- Owner and approver: [names]
- Git revision / PR: [URL or SHA]
- Release version and artifact checksum: [value]
- Previously approved revision: [SHA / task definition / AMI label]
- Recovery mechanism: [exact platform action, not a generic guess]

## Pre-deployment

- [ ] Confirm correct account, region and project.
- [ ] Record API and database health baseline.
- [ ] Confirm CI tests passed, artifact provenance and required reviews.
- [ ] Confirm backup/restore readiness and migration compatibility.
- [ ] Confirm target groups and alarms are operational.
- [ ] Confirm maintenance window, communication and rollback authorization.

## Deployment steps

1. [Existing platform-specific deployment action]
2. [Service or task revision selection]
3. [Health probe and target group observation]
4. [Web dashboard and mobile smoke test]
5. [Release metadata and logs collected]

## Stop and rollback criteria

- Critical smoke test fails, auth or DB unavailable, target unhealthy beyond approved tolerance, unacceptable error/latency or on-call instructs stop.
- Record the failure and last known good revision.
- [Approved rollback command/console action for this platform]
- Validate previous revision restored, `/health/ready` returns 200, web user flow works, mobile can authenticate and create incident.
- Record incident timeline, deviation and next action.

## Sign-off

| Field | Value |
|---|---|
| Trainee | |
| Project | |
| Date/time MYT | |
| Reviewer | |
| Result | Pass / Pass with remark / Fail |
| Before / after evidence | |
| Remaining risks | |
| Formal acceptance | |
