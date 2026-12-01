# Shopono — compact AI context

Baseline: `e1027dcabe03767a3219dbb38d8fca6d70bcf4b8` (2026-12-01). Read this first, then [status](status.md) and the task route in [project-map.json](project-map.json).

## Mission and non-negotiables
Self-hostable Shopify-like SaaS store-builder, not a marketplace. One shared codebase/Bench per deployment group; each merchant store is a Frappe Site with its own database and site files. Separate central platform Site for control-plane metadata. Persian/Iran commerce support is a goal. Prefer open-source, no mandatory paid tooling.

## What exists
13 source files at baseline: root README and gitignore; infrastructure README, env template, compose, nginx config, two app manifests, a Dockerfile, two shell scripts and two app README placeholders. Compose defines **10 services**: mariadb, redis-cache, redis-queue, configurator (one-shot), backend, websocket, frontend, scheduler, worker-short, worker-long. Stock Frappe/ERPNext v16 image is the default. MariaDB 11.8; Redis 7 Alpine; Nginx 1.27 Alpine. Host HTTP default 8089; backend 8000, frontend 8080, websocket 9000. Site example platform.localhost. There is no custom app implementation or CI workflow at baseline.

## Read relevant entry points
- Infrastructure composition: `infrastructure/compose.yaml`, `infrastructure/.env.example`.
- Reverse proxy and assets: `infrastructure/nginx.conf`.
- Site bootstrap: `infrastructure/scripts/create-site.sh`; tenant bootstrap: `infrastructure/scripts/create-tenant.sh`.
- Extra apps: `infrastructure/apps.json`, `infrastructure/images/custom/{Dockerfile,apps.json}`.
- Planned custom apps: `infrastructure/apps/commerce_platform/README.md`, `infrastructure/apps/commerce_iran/README.md`.

## Current blockers
Configurator combines folded YAML with a shell heredoc; review/replace using official bench set-config pattern. Host tenant script assumes exported env vars. Site creation and custom image need end-to-end testing. Compose uses dev bench serve and standalone nginx; assets/headers need review. Webshop, Payments, Builder are not installed by provisioning scripts. No control plane, tenant automation, business API, license or production readiness proven.

## Target direction (not implemented)
Shared image, platform registry and privileged provisioning worker, independent Site DBs, merchant/storefront UX, payment/shipping/localization, backups and observability. Protect tenant routing, secrets and file access. Never expose Docker socket or DB root to web handlers.

## Working contract
Follow root AGENTS.md. Do not invent APIs, schema, runtime success or completion percentages. Check current source and upstream version before changes. Prefer topic branches. Verify with `python3 document/tools/context.py --check`; runtime acceptance in [testing](testing.md). Report exact tests and limitations; update knowledge files with source changes.
