# Interfaces and data contracts

## Implemented / source-observed
No custom Python, JS, API, DocType or schema in repository. Frappe's upstream APIs are not Shopono-defined APIs.

| Interface | Input | Observed behavior |
|---|---|---|
| Docker Compose | infrastructure/.env | Ten service definitions; defaults in .env.example |
| create-site.sh | optional site argument or SITE_NAME, ADMIN_PASSWORD, DB_ROOT_PASSWORD | Inside bench: checks list-apps, new-site installs erpnext, sets default |
| create-tenant.sh | site argument, optional admin password, exported ADMIN_PASSWORD/DB_ROOT_PASSWORD | Host script: compose exec new-site, install erpnext, set host_name |
| HTTP | host HTTP_PORT default 8089 | nginx -> backend:8000 |
| Socket.IO | /socket.io, host port 9000 also mapped | nginx -> websocket:9000 |

These interfaces are observed definitions, not proof they work. See [status](status.md).

## Proposed domain model (not present)
Platform Site: Tenant (stable id, site, owner, deployment group, lifecycle state), Domain (unique normalized hostname, verification state), Provisioning Job (idempotency key, step, attempt, error summary), Plan/Subscription, Audit Event, Backup metadata. Do not persist DB root secrets in tenant records.

Tenant Site: use ERPNext/Webshop entities for product, stock, customer, order and invoice where possible; avoid duplicate source of truth. Payment reference and provider event need unique constraints; monetary base and conversion must be specified per provider. Iran currency direction: store canonical currency explicitly, integer minor/base amounts where appropriate, display toman with explicit conversion.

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
  Suspended --> Deleting: authorized retention policy
  Deleting --> Deleted
```

Provisioning must validate domain, reserve identity atomically, create Site/database, install pinned apps, create merchant roles, verify health and activate. On failure record the completed steps and reconcile safely; never blindly delete or recreate an existing site.

## API policy (proposed)
Define versioned contracts only when implementation starts; authorization derives from verified principal and tenant context, not a client-supplied tenant id. Idempotency for provisioning/payments. Document error shapes, permission checks, event schema and audit trail alongside tests. No fictitious OpenAPI routes in this snapshot.
