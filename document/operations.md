# Operations and troubleshooting

Read [status](status.md) first: baseline startup has known blockers. Do not treat this runbook as a successful deployment recipe. Run on a disposable development environment unless approved.

## Inspect without mutating
From repository root:
```bash
cd infrastructure
# Use a private, correctly populated .env (never commit it).
docker compose --env-file .env config --quiet
docker compose --env-file .env ps -a
docker compose --env-file .env logs --tail=100 configurator backend frontend
```
Review logs locally and redact credentials and tenant information before sharing. Do not paste expanded Compose config or site_config.json into public issues.

## Baseline intended bootstrap (requires fixes/testing)
Copy .env.example to .env only if absent, replace all placeholders, pull approved pinned images, start MariaDB/Redis and configurator, create platform Site with create-site.sh inside backend, then start services. The repository's infrastructure/README.md gives historical commands; do not run them blindly. Avoid overwriting existing .env or volumes. Do not pass real passwords in chat.

## Diagnose by symptom
| Symptom | Evidence to collect | Likely area |
|---|---|---|
| configurator exited nonzero | configurator logs, YAML command | folded heredoc / common config |
| Redis localhost refused | common config keys, service health (redacted) | wrong redis host or missing config |
| site does not exist | bench site directory names, list-apps | provisioning never completed |
| DB root login prompt | command flags, DB health, credentials verified privately | explicit db-root-username, root host grants |
| HTTP timeout | ps, nginx/backend logs, port binds | backend readiness / nginx proxy |
| CSS/JS 404 | browser network and nginx logs | assets paths or build |
| wrong Site | Host header, edge routing, known Site names | tenant routing |

Local smoke requests after services are ready:
```bash
curl -fsS --max-time 10 -H 'Host: platform.localhost' http://127.0.0.1:8089/api/method/ping
docker compose --env-file .env exec -T backend bench --site platform.localhost list-apps
```

## Production direction
Use official frappe_docker patterns, a pinned common image, private MariaDB/Redis, trusted edge with TLS, readiness, scoped provisioning credentials and scheduled encrypted off-host backups. Establish restore and migration procedures before commercial tenants.

Vercel may host a separate frontend or landing page; it is not the Docker/MariaDB/Redis/worker runtime. No active Shopono Vercel deployment confirmed by this snapshot.
