# Storefront engine assessment

Reviewed 2026-12-01. Upstream [Shop snapshot](https://github.com/frappe/shop/tree/fb3282081c50ad2d3d04963e8de1bf94b614547e), MIT, develop, no releases observed. Official README explicitly warns that schema/API/theme internals are unstable and recommends fresh Sites only.

| Criterion | Webshop baseline | Shop source evidence |
|---|---|---|
| ERPNext commerce | supported dependency | Item, Item Price, Bin, Sales Order integration |
| Merchant dashboard | ERPNext/Webshop | /shop Frappe UI dashboard |
| Visual pages | Builder separate | Builder storefront pages native |
| Switch themes | custom integration needed | shop.themes.apply_theme POST, clone/republish and tracking |
| Preserve theme edits | custom integration needed | retained clones by template group; verify shared components |
| Draft preview before switch | not established | upstream apply publishes immediately; requires separate design |
| Permission safety | verify | Shop Manager/System Manager checks; Builder Website Manager/System Manager permissions broad |
| Production stability | v16 candidate not verified | upstream explicitly preview; no migrations guarantee |

Source: [hooks](https://github.com/frappe/shop/blob/fb3282081c50ad2d3d04963e8de1bf94b614547e/shop/hooks.py), [themes](https://github.com/frappe/shop/blob/fb3282081c50ad2d3d04963e8de1bf94b614547e/shop/themes.py), [theming guide](https://github.com/frappe/shop/blob/fb3282081c50ad2d3d04963e8de1bf94b614547e/docs/theming.md), [E2E theme tests](https://github.com/frappe/shop/blob/fb3282081c50ad2d3d04963e8de1bf94b614547e/e2e/tests/themes.spec.ts), [Frappe safe_exec](https://github.com/frappe/frappe/blob/v16.61.0/frappe/utils/safe_exec.py).

## Go/no-go runtime gates (all pending)
| ID | Verification |
|---|---|
| S1 | Build pinned candidate with Frappe/ERPNext v16.61, Payments v16.0.2, Builder v1.40.1, Shop snapshot; record image digest/versions |
| S2 | Fresh single Site, storefront home/product listing, /shop and /builder; no unsafe dev settings |
| S3 | Create synthetic item, stock and price; guest cart and COD order; verify ERPNext order |
| S4 | Apply theme A, edit, switch B, return A; verify edits, products/orders unchanged, shared components unaffected |
| S5 | Draft/preview/publish and rollback without exposing unfinished pages; implement gaps if upstream lacks this |
| S6 | Merchant least-privilege: no platform access, arbitrary Python, raw template scripts or privileged config; test API bypasses |
| S7 | Separate disposable Sites/Benches for isolation tests; no shared Bench server_script_enabled for merchant workloads |
| S8 | Migration and rollback rehearsal on synthetic data; inspect upstream stability and maintenance |
| S9 | Mobile, RTL, checkout and accessibility |
No production use unless S1–S9 are satisfied or reviewed alternative is selected.

Lab: [runbook](../infrastructure/labs/shop/README.md). Upstream E2E tests are reference, not results from Shopono. Use synthetic data and trusted local operator only. Webshop remains default.
