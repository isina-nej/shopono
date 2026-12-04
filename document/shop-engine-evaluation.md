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

## User-reported local runtime evidence (2026-12-01)
- Custom image built successfully: shopono/shop-lab:fb328208, reported manifest list SHA256 84fb6c8e47ee5f0afa63ca5edda674b50997685a0c1fde01a093f5fb4a3ac11f. Installed app versions frappe 16.61.0, erpnext 16.61.0, payments 16.0.2, builder 1.40.1, shop 0.0.1. Configurator exited 0; nine services up; ping, protected route, unknown Host rejection and home HTTP 200 passed.
- User CLI route test 1: four 30s timeouts (/, /shop, /builder, /products); cart 200 in 8.356s, checkout/login 200, /app 301. Repeat: home 0.433s, shop 0.290s, builder 0.260s, products 0.424s, cart 0.389s, checkout 0.457s, login 0.318s (all 200); /app 301. Route status does not establish authenticated UI functionality; timeout cause unresolved.
- Theme catalog returned frappe and dot, 11 pages each. CLI apply_theme dot -> active_theme dot -> home HTTP 200 in 0.763589s; apply_theme frappe -> active_theme frappe -> home HTTP 200 in 0.523212s. Confirms basic switch/return, not preservation of edits, atomicity or UI least-privilege.
- Reported local image disk usage 8.86 GB, content 1.76 GB; MariaDB directory 290 MB; idle sample containers approx 431 MiB. Not load or sizing benchmark.
S1 passed as user-reported build evidence; S2/S4 partially passed; S3 and S5–S9 open. No production authorization. No automatic adoption of Frappe Shop into shared merchant Bench.
