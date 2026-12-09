# Functional acceptance and test cases

Each test is conducted with **synthetic training data only**. API endpoint details are also available via `/docs` after starting FastAPI.

| Test ID | Actor | Given / Action | Expected result | Module |
|---|---|---|---|---|
| T01 | Any | GET `/health/live` | 200, `status=alive` | Linux, deployment |
| T02 | Any | GET `/health/ready` with DB available | 200, `status=ready`; project and release shown | AWS, infra |
| T03 | Any | GET `/health/ready` with staging readiness-failure enabled | 503; liveness remains 200 | Deployment, Linux |
| T04 | Dispatcher | Sign in with correct synthetic password | Valid bearer session | App/CI |
| T05 | Anonymous | GET `/api/work-orders` | 401 | CI, security |
| T06 | Dispatcher | Create work order assigned to technician | 201 and row appears in dashboard | All |
| T07 | Technician | Attempt to create work order | 403 | CI, test |
| T08 | Technician | View unassigned / other technician's work order | 403 for direct access | Test/security |
| T09 | Technician | Move Open → In Progress → Resolved | Two successful updates | Mobile, test |
| T10 | Technician | Move Open directly to Resolved | 409 conflict | CI, test |
| T11 | Technician | Report incident against assigned work order | 201, incident visible to dispatcher | Mobile, AWS |
| T12 | Dispatcher | Inspect `/api/audit` | New changes have actor/action/time | Cloud, support |
| T13 | Dispatcher | Inspect `/api/metrics` | Status and incident counts are correct | Monitoring |
| T14 | All | Lose internet during a mobile status change | Change is queued locally; manual sync after return | Flutter |
| T15 | Technician | Attempt reassigning or priority edit | 403 | Security |
| T16 | Authorized | Upload <= 2 MB PNG/JPEG/PDF with configured S3 bucket | S3 object written, key in audit; no public URL | AWS |
| T17 | Authorized | Create incident with configured SES sender | Email delivery API attempted; failure does not erase incident | AWS |
| T18 | Trainee | PR includes incorrect change that fails automated check | CI blocks merge/release | CI/CD |
| T19 | Trainee | Deploy staging revision then roll back | Previous healthy revision restored and logged | Deployment |
| T20 | Trainee | Release build Android/iOS using staging URL | Artifacts and evidence; no production store publication | Flutter |

## Example API smoke-test sequence

```bash
BASE=http://127.0.0.1:8000
curl -fsS "$BASE/health/live"
curl -fsS "$BASE/health/ready"
curl -fsS "$BASE/api/config"

# Credentials should be entered interactively and not committed in scripts/history.
read -r -p 'Synthetic username: ' USERNAME
read -r -s -p 'Synthetic password: ' PASSWORD; echo
# Python available on training host; token printed only in local terminal (do not screenshot or log it).
export BASE USERNAME PASSWORD
TOKEN=$(python3 - <<'PY'
import json,os,urllib.request
payload=json.dumps({'username':os.environ['USERNAME'],'password':os.environ['PASSWORD']}).encode()
request=urllib.request.Request(os.environ['BASE']+'/api/login',data=payload,headers={'Content-Type':'application/json'})
print(json.load(urllib.request.urlopen(request))['access_token'])
PY
)
curl -fsS "$BASE/api/work-orders" -H "Authorization: Bearer $TOKEN"
unset TOKEN PASSWORD
```

Do not store bearer tokens in CI job logs, screenshots, terminal recordings or project documentation.
