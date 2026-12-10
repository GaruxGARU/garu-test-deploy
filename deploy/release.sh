#!/usr/bin/env bash
# Activates an unpacked FieldOps release on the EC2 host and health-checks it.
# If the new release is unhealthy, it switches back to the previous one automatically.
#
#   Deploy or roll back:  bash /opt/fieldops/releases/<version>/deploy/release.sh <version>
set -euo pipefail

BASE=/opt/fieldops
VERSION="${1:?usage: release.sh <version>}"
HEALTH_URL=http://127.0.0.1/health/ready

if [[ ! -d "$BASE/releases/$VERSION" ]]; then
  echo "Release $VERSION not found. Available (newest first):"
  ls -1t "$BASE/releases"
  exit 1
fi
[[ -f "$BASE/shared/backend.env" ]] || { echo "Missing $BASE/shared/backend.env (see docs/CICD.md)"; exit 1; }

previous=""
[[ -L "$BASE/current" ]] && previous="$(basename "$(readlink -f "$BASE/current")")"

activate() {
  local v="$1" dir="$BASE/releases/$1"

  echo "--> Installing Python dependencies for $v"
  [[ -x "$BASE/venv/bin/python" ]] || python3 -m venv "$BASE/venv"
  "$BASE/venv/bin/pip" install -q -r "$dir/backend/requirements.txt"

  echo "--> Creating any missing database tables"
  ( set -a; . "$BASE/shared/backend.env"; . "$dir/release.env"; set +a
    cd "$dir/backend" && "$BASE/venv/bin/python" -m app.init_db )

  echo "--> Installing systemd and nginx config from the release"
  sudo install -m 644 "$dir/deploy/fieldops-api.service" /etc/systemd/system/fieldops-api.service
  sudo install -m 644 "$dir/deploy/nginx-fieldops.conf" /etc/nginx/sites-available/fieldops
  sudo ln -sfn /etc/nginx/sites-available/fieldops /etc/nginx/sites-enabled/fieldops
  sudo rm -f /etc/nginx/sites-enabled/default
  sudo nginx -t -q
  sudo systemctl daemon-reload

  echo "--> Switching current -> $v"
  ln -sfn "$dir" "$BASE/current.new" && mv -T "$BASE/current.new" "$BASE/current"
  sudo systemctl enable -q fieldops-api
  sudo systemctl restart fieldops-api
  sudo systemctl reload nginx
}

# Healthy = /health/ready answers 200 AND reports the release we just activated.
healthy() {
  local v="$1" out
  for _ in $(seq 1 20); do
    if out="$(curl -fsS "$HEALTH_URL" 2>/dev/null)" && grep -qF "\"release\":\"$v\"" <<<"$out"; then
      echo "$out"
      return 0
    fi
    sleep 3
  done
  return 1
}

activate "$VERSION"

if healthy "$VERSION"; then
  echo "✅ $VERSION is live"
  # Keep the 5 newest releases, and never delete the one that is live.
  live="$(readlink -f "$BASE/current")"
  ls -1dt "$BASE"/releases/*/ | tail -n +6 | while read -r old; do
    [[ "$(readlink -f "$old")" == "$live" ]] || rm -rf "$old"
  done
  exit 0
fi

echo "❌ $VERSION failed the health check"
curl -sS "$HEALTH_URL" || true
echo
sudo journalctl -u fieldops-api -n 30 --no-pager || true

if [[ -n "$previous" && "$previous" != "$VERSION" ]]; then
  echo "--> Rolling back to $previous"
  activate "$previous"
  if healthy "$previous"; then
    echo "↩️  Rolled back to $previous"
  else
    echo "⚠️  Rollback to $previous is also unhealthy"
  fi
fi
exit 1
