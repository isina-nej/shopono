# Mega reference theme and Theme SDK v1 — first increment

Status: fixture-only reference implementation, not installable on merchant Sites yet. The public Next.js application serves an isolated design lab at /theme-lab/mega/. Existing marketing routes and tenant stack are untouched. Original Persian RTL multi-category retail design, no copied Digikala logos or assets, no new dependency.

## Delivery format
- [manifest](../frontend/themes/mega/theme.json): engine and pinned compatibility targets (not verified adapter compatibility), 13 logical view identifiers, 8 read bindings, 8 action identifiers and five home sections.
- [settings schema](../frontend/themes/mega/settings.schema.json) and [defaults](../frontend/themes/mega/settings.defaults.json): 22 typed fields, including tokens, text, logo/banner raster references, columns, device display and motion preset.
- [bindings](../frontend/themes/mega/bindings.json): declarative read/action contracts. IRR integer source prices, whole toman display, authentication and quote/payment authority must remain server side.
- [SDK](../frontend/themes/mega/sdk.mjs): structural validation of known v1 reference manifests, typed setting validation, immutable section ordering, integer currency formatting. Not a ZIP importer, full JSON Schema validator or security certification.
- [fixture adapter](../frontend/themes/mega/fixture.mjs): six synthetic products, categories, brands and local cart with inventory bounds. No real data, authentication, payment or orders.
- [renderer/editor](../frontend/components/mega-theme.jsx): responsive preview, editable settings, five movable/hideable home sections, in-memory draft/published snapshots, JSON export. Product gallery is illustrative vector art and color choice, not real variant/SKU selection. No persistent revision store or upload service; image settings accept tenant-local raster references only, actual assets are not delivered by the lab. Checkout/account/auth/order/confirmation are disabled or informational views; not implemented live routes.
- [unit tests](../frontend/tests/mega-theme.test.mjs) and [browser test](../frontend/e2e/mega.spec.mjs): source added, execution pending.

## Run locally
From frontend: npm ci; npm test; npm run dev. Open http://127.0.0.1:3004/theme-lab/mega/. Production static export: npm run build; npm run preview. Browser: npx playwright install chromium; npm run test:e2e. From root run python3 document/tools/context.py --check.

## Remaining integration gates
1. Define canonical versioned page/component schemas, asset manifest/digest verification, package importer and validation of untrusted archives. Current reference package is not native Builder export and has no installer.
2. Build reviewed adapter from contract to native Webshop and Builder on synthetic tenant Sites, using trusted host and session context; never grant Website Manager or arbitrary executable code to merchants.
3. Add tenant-local persistent configuration and versioned drafts/publish/rollback; prove A -> B -> A preserves edits, component identity and commerce data. No shared mutable tenant state.
4. Implement safe media uploads, reusable block/section insertion, per-breakpoint layout properties and merchant authorization; real checkout, customer, order and variant integration; server-authoritative totals and idempotent order submission.
5. Exercise access, cross-tenant session/file/cache negative tests and actual browser/mobile acceptance before release. No deploy or migration authorized.

Asset reference input validates on blur or Enter, so complete safe paths can be typed. This is not a media upload service. Latest source 903713d6597807710e04e8f9e1ba3c0518d4e487.
