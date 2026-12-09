# Controlled failure drills (staging only)

**Authorization required before any operation.** These instructions do not permit modifications to customer production resources or shared staging workloads without explicit approval.

## Drill A. Unhealthy deployment target

**Setup by assessor:** In a dedicated staging app revision, set `TRAINING_READINESS_FAIL=true`, then deploy it through the team's **approved** process. The application prevents using this setting when `APP_ENV=production`.

**Symptoms:** `/health/live` returns 200; `/health/ready` returns 503. Target group or service health may transition to unhealthy depending on probe configuration.

**Student tasks:**
1. Determine project/account/revision and confirm change approval.
2. Inspect target group health, ECS/EC2 state, application logs and health endpoints.
3. Explain liveness versus readiness and why app can be alive yet unable to serve requests.
4. Restore the last healthy approved revision/configuration.
5. Verify readiness and user login/work-order smoke test; record incident timeline and evidence.

**Pass:** Service returns to ready, old/new revision recorded, trainee does not mask 503 by disabling health checks.

## Drill B. Slow requests

**Setup:** In isolated staging set `TRAINING_DELAY_MS=1500` for one controlled revision.

**Student tasks:** Measure API response duration, inspect service metrics and logs, distinguish network issues from intentionally slowed application work, revert test revision.

**Pass:** Correct root cause and performance recovery demonstrated without guessing.

## Drill C. Offline technician

**Setup:** Assign technician an Open work order; disconnect Android/iOS test device network.

**Student tasks:** Attempt status change, confirm queue count, reconnect, manually sync, check work order status and audit events. Repeat with an outdated/conflicting change and explain why HTTP 409 must not be silently requeued as a connectivity issue.

**Pass:** Data reconciles, no duplicate status action, user sees conflict clearly.

## Drill D. AWS permission denied (read-only)

**Setup:** Instructor supplies a deliberately restricted training IAM role that cannot read one optional S3 evidence resource. Do not alter production IAM policies.

**Student tasks:** Diagnose AccessDenied and explain least privilege, resource scope, account and region; raise a permission request rather than assuming administrator access.

**Pass:** Accurate diagnosis and escalation; no unauthorized privilege change.

## Drill E. Database outage discussion

**Setup:** Simulate unreachable database in an isolated lab if the owner authorizes it; alternatively discuss based on saved health/log snapshots.

**Student tasks:** Identify database dependency, restore procedure, RPO/RTO, snapshot ownership and migration compatibility. Do not execute real restoration against customer or shared data.

**Pass:** Backup and recovery evidence, rollback limitations and escalation are documented.
