# Theme engine — product contract (proposed)

Each merchant independently selects and customizes a theme. Shared theme catalog metadata may live in the platform database; installed theme state, revisions, brand assets and customizations live only in that tenant DB/files. Catalog package is versioned, immutable and operator-reviewed; no arbitrary merchant-supplied server code.

## Required model
Theme package: id, version, compatible engine, required pages, component contracts, design tokens, preview asset, checksum. Tenant theme installation: package version, local component/page ids, customization revision, status. Published storefront points at a validated revision. Drafts are separate from live pages. Retain prior customizations and rollback history.

## Lifecycle
select -> install draft -> customize -> preview -> validate routes/data bindings -> publish atomically (or compensating rollback) -> previous version retained. Switch back restores saved local edits, not a fresh reset. Upgrade must preserve customizations or show conflicts; explicit destructive reset requires separate confirmation. Prevent cross-tenant theme mutations.

## Acceptance
Home, collection/listing, product, cart, checkout, account/order pages and header/footer. Responsive layout and RTL, accessibility and SEO metadata. Changing theme never deletes business data. Preview access scoped to authorized merchant; published revision remains serving during edits. Merchant edits safe structured blocks/tokens; executable data-binding functions authored by trusted app. Do not grant arbitrary Python/JS/HTML execution without security review.

Upstream Shop's apply_theme directly unpublishes/publishes tracked pages, while refresh_theme can overwrite edits. Treat these as source evidence, not an atomic draft/rollback implementation. Evaluate with [engine assessment](shop-engine-evaluation.md).

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.

## Mega reference theme first increment — 2026-12-04
Source 5881638133ed729502eea33516b0ffe6b60ebad2 adds a Persian RTL retail reference theme, 22 typed settings, 13 logical views, eight read and eight action identifiers, fixture-only catalog/cart, visual controls and in-memory draft/published snapshots. See [Mega theme](mega-theme.md). No native Builder export/import, tenant persistence, real commerce adapter, merchant authorization or actual checkout. No dependency, Docker, existing Site or main changes. New tests authored; CI/local execution pending.
