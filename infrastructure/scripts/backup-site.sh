#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
[[ $# -eq 1 ]] || { echo "Usage: scripts/backup-site.sh <name.localhost>" >&2; exit 2; }
site="$1"
[[ $site =~ ^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+localhost$ && ${#site} -le 253 ]] ||
  { echo "Invalid local Site hostname" >&2; exit 2; }
docker compose --env-file .env exec -T backend bench --site "$site" backup --with-files --compress
echo "Backup requested for $site. Verify artifacts and copy to encrypted off-host storage."
