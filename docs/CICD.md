# CI/CD pipeline

GitHub Actions tests every pull request, packages every merge to `main` as a versioned release, and deploys it to the staging EC2 over SSH after a reviewer approves.

## Flow

```
Pull request ──► Backend tests & lint ─┐
                 Web build ────────────┴─► merge blocked until both pass

Push to main ──► Backend tests & lint ─┐
                 Web build ────────────┴─► Package release ──► [approval] ──► Deploy to staging
                                           fieldops-<version>.tar.gz          scp + release.sh
                                           + .sha256 (kept 90 days)            health check, auto-rollback
```

| File | Purpose |
|---|---|
| `.github/workflows/ci-cd.yml` | Tests, build, release artifact, deploy |
| `.github/workflows/rollback.yml` | Manual rollback to any release still on the server |
| `deploy/release.sh` | Runs on the EC2: installs deps, switches release, restarts, health-checks, auto-rolls back |
| `deploy/fieldops-api.service` | systemd unit (installed by `release.sh`) |
| `deploy/nginx-fieldops.conf` | nginx site (installed by `release.sh`) |
| `backend/ruff.toml` | Lint rules used by the gate |

## Versioning and artifact

- Version: `0.1.<run number>-<short commit SHA>`, e.g. `0.1.12-abc1234`.
- Artifact: `fieldops-<version>.tar.gz` holds the backend source, the built web app, the deploy files and `release.env` (`RELEASE_VERSION`). Its SHA-256 checksum is in the run summary and is verified on the runner and again on the server before unpacking.
- The web app is built once in CI with `VITE_API_BASE_URL=/`, so the same artifact works on any host that runs nginx in front of the API. Node.js is not needed on the server.
- `/health/ready` reports the live version in its `release` field.

## Secrets (GitHub → Settings → Environments → `staging`)

| Secret | Value |
|---|---|
| `EC2_HOST` | Public IP or DNS name of the EC2 |
| `EC2_USER` | `ubuntu` |
| `EC2_SSH_KEY` | Private key of the dedicated GitHub Actions deploy key |
| `EC2_KNOWN_HOSTS` | The EC2's SSH host key line, so the runner can verify the server |

The `staging` environment has a required reviewer, so every deploy and rollback waits for approval. Application secrets (`APP_SECRET`, database password) never leave the server: they live in `/opt/fieldops/shared/backend.env`.

## Server layout

```
/opt/fieldops/
├── current -> releases/0.1.12-abc1234     # switched atomically by release.sh
├── releases/<version>/                    # last 5 kept
├── shared/backend.env                     # server-only config and secrets (chmod 600)
└── venv/                                  # Python virtualenv shared by releases
```

## Deploy

Merge a PR into `main`, then approve the **Deploy to staging** job in the Actions run. The job:

1. Verifies the artifact checksum and copies it to the EC2.
2. Verifies the checksum again, then unpacks it to `/opt/fieldops/releases/<version>`.
3. Runs `release.sh`, which installs dependencies, creates missing tables, installs the systemd/nginx config, switches `current`, restarts the API and reloads nginx.
4. Waits up to 60 s for `/health/ready` to return 200 with the new version.

## Rollback

- **Automatic:** if the new release fails its health check, `release.sh` switches back to the previous release and the job fails.
- **From GitHub:** Actions → **Rollback staging** → Run workflow. Leave the version empty to list the releases on the server, then run again with the version to restore.
- **On the server:** `bash /opt/fieldops/releases/<version>/deploy/release.sh <version>`

## Showing the gate blocks a failing test

1. On a new branch, break an assertion in `backend/tests/test_fieldops.py` (for example expect `"alive"` to be `"dead"`).
2. Push and open a PR: **Backend tests & lint** fails and the merge button stays blocked.
3. Fix the assertion, push again: the checks pass and the PR can be merged.
