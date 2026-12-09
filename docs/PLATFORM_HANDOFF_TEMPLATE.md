# Prepared AWS environment inventory (complete before training)

**This template documents a pre-existing, approved training account. It does not provision infrastructure.** Keep detailed resource IDs in company-controlled storage, not the public repository.

| Item | SAFWA training | DLKS training | Verified by / date |
|---|---|---|---|
| AWS account alias / number (internal only) | TBC | TBC | |
| Region and environment | TBC | TBC | |
| Compute deployment target (ECS / EC2) | TBC | TBC | |
| ECS cluster / service or host | TBC | TBC | |
| ECR repo or existing image registry | TBC | TBC | |
| ALB / listeners / target groups | TBC | TBC | |
| Health check path | `/health/ready` recommended | `/health/ready` recommended | |
| DNS record / approved staging URL | TBC | TBC | |
| API URL (staging, HTTPS) | TBC | TBC | |
| Web URL (staging, HTTPS) | TBC | TBC | |
| PostgreSQL endpoint / DB name (not password) | TBC | TBC | |
| Database backup owner / retention | TBC | TBC | |
| S3 evidence bucket (optional) | TBC | TBC | |
| SES sender/recipient verified (optional) | TBC | TBC | |
| CloudWatch log groups / alarms | TBC | TBC | |
| IAM roles and SSO groups (no keys) | TBC | TBC | |
| Secret manager reference names only | TBC | TBC | |
| Rollback method / last known good revision | TBC | TBC | |
| Mobile signing / publishing owner | TBC | TBC | |
| Training data retention/deletion owner | TBC | TBC | |

## Important deployment contract

The trainer/environment owner must provide the application **runtime contract** for the existing prepared platform (runtime, artifact format, secret injection method, DB endpoint and network). The code intentionally does not include Dockerfiles, cloud templates or deployment actions. A service that requires container images cannot be deployed until the existing platform's build contract is supplied.

## AWS authorization review

- Confirm who is allowed to inspect resources and who can deploy or roll back.
- Confirm prepared security groups do **not** expose the database to the internet.
- Confirm `APP_SECRET`, database password, AWS roles and SES credentials remain in approved secret storage.
- Separate SAFWA and DLKS training environments and audit access to both.
- Provide approved release window, backup coverage and incident escalation contacts.
- Obtain explicit authorization before any readiness fault injection.
