# Operations and troubleshooting

Read [status](status.md). New local stack has not been built end-to-end. Use a fresh Git worktree to avoid old .env and volumes; instructions in [infrastructure README](../infrastructure/README.md). Default project shopono-phase-zero, loopback 8090 (old shopono/8089 not intentionally modified).

## Non-destructive inspection
From infrastructure/:
```bash
docker compose --env-file .env config --quiet
docker compose --env-file .env ps -a
docker compose --env-file .env logs --tail=100 configurator backend frontend
```
Never print expanded config/site_config.json or real passwords. Redact logs.

## Clean bootstrap
Generate .env exclusively with scripts/init-env.sh, build using scripts/build-image.py, provision platform and tenant Sites using wrappers, start stack, run smoke-test.py. Each admin password is entered privately; choose different credentials per store. See [infrastructure README](../infrastructure/README.md).

| Symptom | Evidence / response |
|---|---|
| build refuses moved ref | review lock and upstream compatibility; do not bypass check |
| missing baked assets | verify custom image, not stock ERPNext tag |
| legacy assets directory | stop, backup old Sites; rehearse migration in restored copy |
| configurator failure | inspect sanitized logs; verify MariaDB/Redis health |
| Site missing/unready | inspect provisioning output; do not create readiness marker manually |
| DB root auth | verify existing root password and private .env; changing .env does not reset DB password |
| raw IP 404 | use valid localhost Host (e.g. platform.localhost:8090) |
| HTTP timeout | service health, nginx/backend logs and port collision |
| CSS/JS 404 | baked assets link and image build |
| wrong Site | validate Host, marker, overwritten headers |

## Backup and migration
`bash scripts/backup-site.sh platform.localhost` triggers upstream backup with files inside the Site volume; verify artifacts, encrypt and copy off-host. No automatic backup scheduler or restore is implemented. Before upgrading existing data, capture all Site configs, DB backups and files, preserve original image/tag, restore into isolated test project, run migrations on restored Sites, test application/isolation and rollback plan; only then schedule maintenance. Never run down -v or force new-site on real data.

Production requires trusted TLS ingress, domain allowlist, secrets management, rate limits, monitored backups/restore, migration automation and load tests. Vercel may host a separate landing page, not this stateful Compose stack.

## Platform local dev
Use [control-plane runbook](control-plane.md); dedicated project shopono-platform-dev at 8092, Frappe-only Site, reuses local Shop lab base image but independent volumes. The host bridge targets existing phase-zero Webshop at 8090, not Shop lab 8091. Never print generated .env. Do not delete partial Sites or retry an ambiguous job without reconciliation.

## A1 local handoff
Use [A1/B1](a1-b1.md) to verify existing dev stacks, or create a dedicated scratch platform test project. The scratch project uses a different image, Compose name and volumes; success stops it without volume deletion. Failed attempts retain data for diagnosis; never blindly remove volumes or retry ambiguous requests.

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.
