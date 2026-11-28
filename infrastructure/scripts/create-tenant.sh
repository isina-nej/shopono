#!/usr/bin/env bash
set -Eeuo pipefail

site="${1:?Usage: create-tenant.sh <tenant-site> [admin-password]}"
admin_password="${2:-${ADMIN_PASSWORD:?ADMIN_PASSWORD is required}}"

docker compose exec -T backend bench new-site "$site" \
  --db-root-password "$DB_ROOT_PASSWORD" \
  --admin-password "$admin_password"

docker compose exec -T backend bench --site "$site" install-app erpnext
docker compose exec -T backend bench --site "$site" set-config host_name "https://$site"
echo "Created tenant site $site with an independent database."
