# System architecture: synthetic FieldOps workload

## Components

```mermaid
flowchart LR
  Browser[React / Vite web dashboard] --> Edge[Prepared HTTPS routing / ALB]
  Mobile[Flutter Android / iOS technician app] --> Edge
  Edge --> API[FastAPI FieldOps API]
  API --> PG[(Prepared PostgreSQL)]
  API -. optional .-> S3[Approved S3 evidence bucket]
  API -. optional .-> SES[Approved SES sender]
  API --> Logs[Application / CloudWatch logs]
```

### Boundaries and security

- Two independent training deployments, `PROJECT_CODE=SAFWA` or `PROJECT_CODE=DLKS`.
- Backend authorization checks roles and ticket assignments; UI hiding alone is never sufficient.
- HMAC-signed bearer access token expires after 8 hours; demo identity provider is not production-grade.
- SQLAlchemy binds parameters rather than interpolating SQL input; API limits list results to 100.
- Evidence objects are written with AES256 server-side encryption, generated object keys and no public URLs.
- AWS SDK uses **ambient IAM role credentials**, not configured static access keys.
- Alerts are optional and SES failures do not discard the incident record.
- All status transitions are intentionally linear: Open → In Progress → Resolved; reopen requires a new enhancement request.
- API returns health endpoints independent from bearer login, so load balancer probes can use them.
- `APP_ENV=production` rejects fault injection settings and SQLite database configuration.

### Data model

| Table | Key columns | Use |
|---|---|---|
| `users` | id, username, password_hash, role, active | Synthetic dispatcher/technician identities |
| `work_orders` | title, site, priority, status, assigned_to, timestamps | Work order workflow |
| `incidents` | work_order_id, severity, message, created_by | Field incident reports |
| `audit_events` | entity, entity_id, action, actor, details, timestamp | Administrative audit trace |

### Request path example

1. Dispatcher logs into React web with synthetic training credentials.
2. API returns temporary bearer token; client holds it in memory.
3. Dispatcher creates work order and assigns `tech.amin`.
4. Technician logs into Flutter application, retrieves assigned orders via API.
5. Technician advances status or creates incident; API checks assignment and status transition.
6. API commits to PostgreSQL. S3/SES optional integrations use supplied company-managed IAM role.
7. Readiness and logs help trainee validate deployments, errors and the rollback result.

## Limitations (deliberate)

Not a production application: no SSO/ADFS, central auth, multi-user invitations, comprehensive migrations, token revocation, record encryption at rest beyond AWS defaults, attachment malware scanning, complete mobile conflict resolution, background job service, availability SLA, load-test suite or full disaster-recovery implementation. Staging data must remain synthetic.
