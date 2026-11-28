#!/usr/bin/env bash
set -Eeuo pipefail

cd /home/frappe/frappe-bench
site="${1:-${SITE_NAME:?SITE_NAME is required}}"
admin_password="${ADMIN_PASSWORD:?ADMIN_PASSWORD is required}"
db_root_password="${DB_ROOT_PASSWORD:?DB_ROOT_PASSWORD is required}"

if bench --site "$site" list-apps >/dev/null 2>&1; then
  echo "Site already exists: $site"
  exit 0
fi

bench new-site "$site" \
  --db-root-password "$db_root_password" \
  --admin-password "$admin_password" \
  --install-app erpnext \
  --set-default

echo "Created site $site"
