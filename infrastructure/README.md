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
