#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
[[ $# -eq 1 ]] || { echo "Usage: scripts/create-tenant.sh <name.localhost>" >&2; exit 2; }
site="$1"
[[ $site =~ ^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+localhost$ && ${#site} -le 253 ]] ||
  { echo "Invalid local Site hostname" >&2; exit 2; }
[[ -f .env ]] || { echo "Run scripts/init-env.sh first" >&2; exit 1; }
if [[ -z "${ADMIN_PASSWORD:-}" ]]; then
  [[ -t 0 ]] || { echo "Set ADMIN_PASSWORD in the local environment for non-interactive use." >&2; exit 2; }
  read -rsp "New unique Site Administrator password (at least 16 characters): " ADMIN_PASSWORD
  printf '\n' >&2
fi
[[ ${#ADMIN_PASSWORD} -ge 16 ]] || { echo "Administrator password too short." >&2; exit 2; }
export ADMIN_PASSWORD
compose=(docker compose --env-file .env)
"${compose[@]}" up -d --wait --wait-timeout 180 mariadb redis-cache redis-queue
"${compose[@]}" up -d configurator
"${compose[@]}" wait configurator
config_id="$("${compose[@]}" ps -a -q configurator)"
[[ -n "$config_id" && "$(docker inspect -f '{{.State.ExitCode}}' "$config_id")" == 0 ]] ||
  { echo "Configurator failed; inspect sanitized logs." >&2; exit 1; }
"${compose[@]}" run --rm --no-deps -T -e ADMIN_PASSWORD provisioner "$site"
unset ADMIN_PASSWORD
