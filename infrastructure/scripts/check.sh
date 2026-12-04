#!/usr/bin/env bash
# Offline tests plus optional native validators. No images or live databases started.
set -Eeuo pipefail
cd "$(dirname "$0")/../.."
root="$PWD"
python3 -m unittest discover -s infrastructure/tests -v
python3 -m unittest discover -s infrastructure/apps/commerce_platform/tests -v
python3 document/tools/context.py --check
if command -v docker >/dev/null && docker compose version >/dev/null 2>&1; then
  DB_ROOT_PASSWORD=synthetic-validation-only-0123456789 docker compose \
    --env-file infrastructure/.env.example -f infrastructure/compose.yaml config --quiet
  echo "PASS: Compose model validation"
else
  echo "SKIP: Docker Compose unavailable"
  [[ "${REQUIRE_TOOLS:-0}" != 1 ]] || exit 1
fi
if command -v nginx >/dev/null; then
  temp="$(mktemp -d)"
  trap 'rm -rf "$temp"' EXIT
  cat > "$temp/nginx.conf" <<EOF
worker_processes 1;
pid $temp/nginx.pid;
error_log stderr;
events { worker_connections 64; }
http {
  access_log off;
  client_body_temp_path $temp/body;
  proxy_temp_path $temp/proxy;
  fastcgi_temp_path $temp/fastcgi;
  uwsgi_temp_path $temp/uwsgi;
  scgi_temp_path $temp/scgi;
  include $root/infrastructure/nginx.conf;
}
EOF
  nginx -e stderr -t -c "$temp/nginx.conf"
else
  echo "SKIP: nginx unavailable"
  [[ "${REQUIRE_TOOLS:-0}" != 1 ]] || exit 1
fi
