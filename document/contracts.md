# Interfaces and data contracts

## Source-observed local interfaces
| Interface | Input | Behavior |
|---|---|---|
| init-env.sh | absent .env | exclusive creation; random DB root secret, mode 0600 |
| build-image.py | .env, apps.json, dependencies.lock.json | verifies refs, official upstream build, tags image after checks |
| create-site.sh | optional local hostname; SITE_NAME from Compose | platform wrapper |
| create-tenant.sh | local hostname, password prompt or local ADMIN_PASSWORD env | waits for DB/Redis/configurator; invokes operator provisioner |
| provision.py | hostname, DB_ROOT_PASSWORD and ADMIN_PASSWORD | validates, serializes, creates Site and installs apps, verifies then marks ready |
| nginx | HTTP localhost:8090 default; validated *.localhost Host | edge Site routing and static assets; unknown/unready returns 404 |
| backup-site.sh | local hostname | invokes Bench backup with files |
| smoke-test.py | site names, optional --port | ping/negative HTTP probes |

No custom API, DocType or schema is implemented in repository. Frappe upstream APIs are not Shopono-defined APIs.

## Proposed domain contracts
Platform Site: Tenant (stable id, site, owner, deployment group, lifecycle state), Domain (unique normalized hostname, verification state), Provisioning Job (idempotency key, step, attempt, error summary), Plan/Subscription, Audit Event, Backup metadata. Do not persist DB root secrets in tenant records.

Tenant Site: use ERPNext/Webshop entities for product, stock, customer, order and invoice where possible. Payment reference/provider event need unique constraints; monetary base and conversion must be specified per provider. Iran currency direction: canonical currency explicitly, integer minor/base amounts where appropriate, display toman with explicit conversion.

## Proposed lifecycle
```mermaid
stateDiagram-v2
  [*] --> Requested
  Requested --> Provisioning
  Provisioning --> Active
  Provisioning --> Failed
  Failed --> Provisioning: controlled retry
  Active --> Suspended
  Suspended --> Active
  Suspended --> Deleting
  Deleting --> Deleted
```

Current manual provisioner only handles new and already-ready Sites; incomplete Sites require manual review, not automated rollback. Future platform API must validate identity, reserve domain atomically, maintain auditable job state and reconcile failure. Version contracts when implemented; authorization from verified principal and tenant context, not client tenant ID.

## Native platform MVP interfaces
commerce_platform.api.overview GET (Owner/Operator), request_store POST (slug, display_name; Owner/Operator), retry POST (job; Owner only). Responses contain job/state metadata only. Local non-whitelisted commerce_platform.operator.inspect/claim/finish/fail (Administrator CLI, no HTTP) enforce state and attempt. Finish requires all five boolean evidence checks. Native DocTypes Shopono Tenant, Shopono Provisioning Job, Shopono Audit Event. No root/admin passwords, arbitrary URLs or shell commands in API payload. See [control plane](control-plane.md).

## Mega reference theme first increment — 2026-12-04
Source 5881638133ed729502eea33516b0ffe6b60ebad2 adds a Persian RTL retail reference theme, 22 typed settings, 13 logical views, eight read and eight action identifiers, fixture-only catalog/cart, visual controls and in-memory draft/published snapshots. See [Mega theme](mega-theme.md). No native Builder export/import, tenant persistence, real commerce adapter, merchant authorization or actual checkout. No dependency, Docker, existing Site or main changes. New tests authored; CI/local execution pending.
