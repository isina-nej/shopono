#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
[[ $# -le 1 ]] || { echo "Usage: scripts/create-site.sh [name.localhost]" >&2; exit 2; }
site="${1:-}"
if [[ -z "$site" ]]; then
  site="$(docker compose --env-file .env config --environment | sed -n 's/^SITE_NAME=//p')"
  site="${site:-platform.localhost}"
fi
exec bash scripts/create-tenant.sh "$site"
