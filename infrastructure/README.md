# Shopono phase-zero infrastructure

Local development only. No public listener, TLS, custom domains or verified production operation. Requires Linux, Docker Engine, Compose v2 with wait support, BuildKit, Git, Python 3.10+ and network access. The build may need substantial disk/RAM.

## Clean bootstrap (new disposable volumes)

From infrastructure/:

```bash
bash scripts/init-env.sh
python3 scripts/build-image.py
# Enter a different strong Administrator password for each new Site.
bash scripts/create-site.sh
bash scripts/create-tenant.sh fashion.localhost
bash scripts/create-tenant.sh mobile.localhost
docker compose --env-file .env up -d --wait --wait-timeout 300
python3 scripts/smoke-test.py platform.localhost fashion.localhost mobile.localhost
docker compose --env-file .env ps -a
```

Open http://platform.localhost:8090 and the two tenant hostnames. Raw 127.0.0.1 requests intentionally fail host validation. Use explicit Host headers. The frontend is bound to 127.0.0.1 only; no direct MariaDB, Redis, backend or WebSocket host ports.

The build uses pinned frappe_docker source and a single apps.json plus dependencies.lock.json. Upstream refs checked before and after build, notably Webshop's moving v16 branch; a moved ref requires deliberate lock review. OS packages, MariaDB/Redis series tags and transitive dependencies are not fully locked.

## Existing installation warning

Do not run as an in-place migration of existing volumes. Back up every Site, database, config and files; record original image and compose. Existing DB root passwords are not changed by editing .env. Do not regenerate an existing password. New assets handling refuses legacy asset directories and provisioning refuses unmarked Sites. The generated .env defaults to COMPOSE_PROJECT_NAME=shopono-phase-zero and HTTP_PORT=8090 to avoid the old shopono stack on 8089. Check that the selected port and Compose project are unused before starting. Use a fresh Git worktree so the old .env is not reused. Never remove old volumes or use down -v. Never adopt incomplete Sites by manually touching the readiness marker.

## Daily operation

```bash
docker compose --env-file .env ps -a
docker compose --env-file .env logs --tail=80 configurator backend frontend
docker compose --env-file .env exec -T backend bench --site platform.localhost list-apps
bash scripts/backup-site.sh platform.localhost
python3 -m unittest discover -s tests -v
```

Backup lives in the Site volume; verify and export to encrypted off-host storage. No automatic backup scheduler or restore test is implemented. Do not print .env, full config or site_config.json. Local Docker operators are trusted, can inspect container environments/command lines, and must not expose the provisioner to web requests.

Stop with docker compose --env-file .env down (without -v). For upgrades, rehearse on restored copies with traffic stopped, pin new image, run each Site migration, verify, then resume; never downgrade schema by blindly swapping images. See ../document/testing.md for acceptance gates.

## Local merchant derivative fallback (2026-12-04)
User local diagnostics: Docker Hub registry and auth return HTTP 403 both from host curl and BuildKit; ECR Public TLS handshake timeout twice. PyPI hatchling and GitHub host HTTP 200; no daemon/shell HTTP proxy configured. Python base tag absent from local images; Docker default driver, 98 GiB free and ~50 GB build cache reported. User verified local shopono/shop-lab:fb328208 contains Python 3.14.10, uv 0.13.10, Bench 5.31.1, Frappe/ERPNext 16.61.0, Payments 16.0.2, Builder 1.40.1, Shop 0.0.1, baked assets and node_modules. Login bash reported node missing; pinned upstream recipe sets NVM current/bin in PATH, so derivative uses explicit PATH and verifies node/yarn. Pinned Webshop source has no project runtime Python dependency additions, uses flit_core build backend, two bundles. New explicit --from-shop-lab development fallback verifies recorded base image digest and exact compatible source locks; fetches only pinned Webshop source; creates a new local derivative without an external syntax image, using existing local base and --pull=false. Removes Shop only in derivative, preserves base original and other apps, installs Webshop without re-resolving runtime deps, builds Webshop assets via Frappe's underlying production esbuild task (not full bench rebuild), verifies existing non-Shop manifest entries remain and new JS/LTR/RTL CSS exist, validates import/app inventory in a network-disabled container before tagging. This is not a canonical reproducible build; inherited transitive dependencies and translations have not been independently validated, and local build/runtime tests are pending. No changes to main, existing volumes or A3. Original clean build remains default. Build may still require GitHub and PyPI for flit build requirements; do not disable TLS. Webshop is only a conservative merchant baseline for isolation testing, not final Shop engine selection.
