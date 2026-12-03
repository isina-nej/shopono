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

## A3 commercial front
Shopono also sells ready, assisted semi-custom and bespoke store services plus growth services to merchants. Next.js applies to the official commercial site, not a rewrite of tenant storefronts. See [A3 PRD](frontend/product-requirements.md).
