# Trainee brief: seven-module end-to-end capstone

**Duration:** 7 × 60-minute evaluations (minimum) plus supervised project deployment rehearsals. The 7 hours cover assessment blocks, not the complete 46-hour approved teaching schedule; tasks involving AWS, mobile signing and approvals may require additional time.

## Scenario

A simulated operations team runs one FieldOps application in two independent AWS staging environments. A dispatcher assigns work; technicians use Flutter; an incident is reported; operations staff must observe application health, build a release, deploy safely, diagnose an outage and restore service. A successful trainee leaves evidence that another engineer can reproduce the work.

## Assigned projects

- **Abu:** SAFWA deployment (ECS/ECR emphasis), AWS services as actually provisioned.
- **Mus:** DLKS deployment (Linux/EC2, ECS and database/network emphasis as provisioned).
- **Mirza:** Do the critical deployment, rollback and fault exercises on **both** SAFWA and DLKS, without reusing the other's environment-specific secret/configuration.

Actual scopes and approval rights are determined by the trainer and management. The training app does not imitate customer systems' production databases.

## M1. Git and GitHub, 60 minutes

1. Create a GitHub repository for this sample in an **approved sandbox organization**, not a client repository.
2. Establish `main` and `feature/critical-priority` branches with branch protection according to training policy.
3. Add a fourth priority `Critical` consistently in backend validation, web label and Flutter app. Add/update tests.
4. Commit clearly, open a PR with screenshots, test results and rollback note, request review, merge by approved method.
5. Demonstrate `git fetch`, `git log`, `git diff`, and `git revert` on a safe disposable branch.

**Evidence:** PR URL, reviewer acknowledgment, commit hashes and Git command transcript.

## M2. CI/CD, 60 minutes

1. Design and implement your **own** pipeline in the approved CI system (GitHub Actions if trainer chooses).
2. PR gate: Python API tests, web dependency installation and build, plus static checks; optionally Flutter tests on a runner with the SDK installed.
3. `main` release: produce a versioned artifact, retain it, and deploy only after approved staging gate.
4. Demonstrate secret reference via the organization's approved manager. Never commit secret values.
5. Create a deliberately failing test on a feature branch, show that the gate blocks it, fix and re-run.

**Evidence:** workflow file created by trainee, run URLs, failing/passing stages, artifact identity, approval/rollback design.

## M3. Cloud / AWS, 60 minutes

1. Use individual IAM/SSO identity to confirm correct account and region.
2. Trace the approved deployment from DNS/Route 53 to ALB/target group, application, and the provisioned database.
3. Inspect CloudWatch logs and metrics; describe ECS, ECR, EC2/SSM responsibilities where provided.
4. If resources are supplied, test S3 evidence upload and SES incident notification using authorized scoped IAM permissions.
5. Identify one security-group or IAM misconfiguration **without modifying shared infrastructure**.

**Evidence:** redacted architecture diagram, resource IDs (internal evidence only), logs/metrics screenshots, IAM access findings.

## M4. Infrastructure, 60 minutes

1. Draw request flow and environment separation for SAFWA and DLKS.
2. Explain subnets, security groups, target groups, health check path, container/service network ports and database security.
3. Map what is persistent vs ephemeral; justify PostgreSQL in staging rather than SQLite local file.
4. Show a minimal resource sizing and backup/recovery dependency table.
5. No IaC authoring or provisioning is required; the source intentionally contains **no infrastructure templates**.

**Evidence:** architecture diagram, resource inventory and dependency map.

## M5. Deployment practice, 60 minutes + rehearsal

1. Obtain deployment approval; record old revision, backup status, baseline health and rollback method.
2. Release a versioned API/web revision to the prepared staging environment.
3. Verify `GET /health/ready`, create/login/work-order API smoke test, application metrics and mobile access.
4. Under supervision, enable `TRAINING_READINESS_FAIL=true` in **isolated staging**, observe readiness failure, then restore the approved previous revision or configuration.
5. Explain why rolling back an app image does **not** automatically reverse incompatible database migrations.

**Evidence:** change request, before/after revision IDs, smoke tests, rollback proof and timeline.

## M6. Linux, 60 minutes

1. Access a **training** host/container using approved SSM or SSH credentials.
2. Demonstrate `uname -a`, `uptime`, `free -h`, `df -h`, `ss -lnt`, `journalctl`, `ps`, and appropriate container log inspection.
3. Diagnose a stopped process or an unready target from OS, process, application and cloud evidence.
4. Record a concise incident summary. Do not run destructive commands or change production services.

**Evidence:** sanitized command transcript, root cause and remediation notes.

## M7. Flutter Android & iOS, 60 minutes + release practice

1. Generate Flutter platform wrappers, run `flutter analyze` and `flutter test`.
2. Log in, update an assigned work order, submit an incident and test offline queue synchronization.
3. Set a version/build number and create an Android AAB; explain Play App Signing, package name and release track.
4. On an authorized Mac build agent, explain signing and build an iOS IPA, then describe TestFlight distribution.
5. Confirm APK/AAB and IPA point to the **approved staging API**, not a customer production URL.

**Evidence:** test logs, device screenshots, artifact checksums, training signing screenshots (redacted), rollback/release notes.

## Final capstone: demonstrate without hints

Dispatcher creates a High-priority work order. Technician receives it, starts the job, reports a High incident, and resolves the order. The trainer triggers an approved readiness fault on staging. Trainee identifies it from logs and health checks, then restores a healthy revision. Mobile users reconcile queued changes after connectivity returns. All actions are supported by a change record and evidence package.

**Timebox note:** If the environment requires long builds or store approvals, completion can be evaluated from correctly produced build artifacts and valid release procedures; external store review is not assumed to occur within one hour.
