# Product scope

Status: product direction, not implemented behavior.

## Goal
Enable independent merchants to create and operate branded online stores using shared Shopono infrastructure. A merchant owns their own catalog, inventory, customers, orders and store domain. The platform operator manages tenant lifecycle without turning Shopono into a multi-vendor marketplace.

| Persona | Need |
|---|---|
| Platform operator | Tenant lifecycle, controlled support access, health, backup, subscription administration |
| Merchant owner/staff | Simple catalog, inventory, order, fulfillment and storefront tools |
| Shopper | Browse, cart, checkout and order confirmation |
| Developer/operator | Reproducible deployment, narrow module boundaries, clear runbooks |

## MVP acceptance (proposed)
1. Create platform Site and two merchant Sites using a reproducible procedure.
2. Authenticate as each merchant; prove catalogs, customer records, files and orders cannot cross tenant boundaries.
3. Publish products and complete a test order using supported Webshop flow.
4. Provide merchant onboarding and auditable platform operations with safe retry.
5. Demonstrate independent backup/restore and an upgrade rehearsal.
6. Provide a clear path for Persian/RTL and Iran payments; do not claim regulatory compliance or live gateways before verification.

## Non-goals initially
Marketplace commission, cross-store customer identity, shared catalog, multi-region HA, plugins marketplace, custom headless Next.js app, full Press installation and autonomous AI production access. Revisit by ADR if requirements change.

## Quality constraints
Database-per-Site; shared code, no per-tenant fork; no forced paid dependencies; configuration and secrets separate; simple operator UX; tenant isolation is tested rather than assumed. See [security](security.md).

## Explicit merchant and platform requirements (2026-12-01)
Merchant owns and manages a branded public storefront and private dashboard. Select a theme, customize it visually, preview unpublished changes, publish and switch without losing products, orders or prior edits; mobile and RTL support. Each store has separate database/user and private files. Platform operator manages tenant provisioning, status, domain and plans, theme catalog, backup and auditable scoped support. Merchant must never gain platform privileges or arbitrary server-side code execution. Shared source does not mean shared merchant data. See [theme engine](theme-engine.md) and [control plane](control-plane.md).

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.
