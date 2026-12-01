#!/usr/bin/env bash
set -Eeuo pipefail
cd /home/frappe/frappe-bench
umask 0002
mkdir -p sites
target=/home/frappe/frappe-bench/assets
test -d "$target" || { echo "Image has no baked assets; build the custom image first." >&2; exit 1; }
if [[ -L sites/assets ]]; then
  [[ "$(readlink sites/assets)" == "$target" ]] || { echo "Unexpected assets link; review migration runbook." >&2; exit 1; }
elif [[ -e sites/assets ]]; then
  echo "Legacy assets directory exists; back up and review before switching images." >&2
  exit 1
else
  ln -s "$target" sites/assets
fi
ls -1 apps > sites/apps.txt
bench set-config -g db_host mariadb
bench set-config -gp db_port 3306
bench set-config -g redis_cache redis://redis-cache:6379
bench set-config -g redis_queue redis://redis-queue:6379
bench set-config -g redis_socketio redis://redis-queue:6379
bench set-config -gp socketio_port 9000
bench set-config -g chromium_path /usr/lib/chromium/chromium-headless-shell
echo "Shared configuration ready."
