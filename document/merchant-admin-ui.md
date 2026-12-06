# Dedicated merchant admin UI

## Scope and design

The source of truth is the existing tenant-local Frappe app, not the public Next landing site. The route remains `/shopono-merchant`. The console uses a separate full-width RTL composition with a green visual identity, right navigation, overview, four recent-record cards, quick links, and responsive layout for phones and tablets. CSS is scoped to the merchant console. Local search filters only the already rendered records, without calling an API or changing data. It is hidden when JS is unavailable or there are no records. No externally loaded fonts or scripts are added; the system font stack uses Vazirmatn if available.

| Existing capability | Dedicated console |
|---|---|
| Item | Recent permission-filtered record names, link to /app/item |
| Sales Order | Recent permission-filtered record names, link to /app/sales-order |
| Customer | Recent permission-filtered record names, link to /app/customer |
| Warehouse | Recent permission-filtered record names, link to /app/warehouse |
| Full ERPNext tools | Existing /app entry point retained |
| Storefront | Native /all-products preview link |

Counts represent only displayed records (0–5 per permitted section), not all products, orders, stock, revenue or customer totals. Native list/forms continue to enforce permissions and perform mutations. No fake charts, payments, billing, theme publishing or inventory quantities. Those require separate feature development or verified native integration, not just styling.

## Controller discovery correction

Pinned upstream [Frappe TemplatePage](https://github.com/frappe/frappe/blob/v16.61.0/frappe/website/page_renderers/template_page.py) replaces hyphens with underscores in controller filenames. Preserve public HTML routes; Python modules now use shopono_merchant.py and shopono_account.py. The unchanged controllers call require_audience before any data access and set no_cache. The merchant uses the pinned [base template](https://github.com/frappe/frappe/blob/v16.61.0/frappe/templates/base.html) with local content and colocated CSS/JS, suppressing storefront banner/nav/footer only on this route. No changes to Frappe core, roles, DB isolation, authorization policy or native forms. The customer visual design and platform design are unchanged.

## Acceptance

Offline policy tests verify discovered controllers, Guest denial, all four permitted routes and Customer Website User boundaries. A dedicated browser workflow renders the actual Jinja template against a synthetic parent with the same blocks and tests Chromium widths 1440, 1024, 768, 390, 320, record escaping, local filtering, missing permissions, empty state and no-JS native links. This is not a real Frappe server or authentication test. Live login, session isolation and native operations still require the local Panel Lab.

## Update an already running isolated Panel Lab

From the same worktree containing the ignored .panel-lab workspace, update source to the reviewed revision. Run:

```bash
python3 document/tools/context.py --check
python3 infrastructure/scripts/panel-lab.py build
cd infrastructure/.panel-lab
docker compose --env-file .env up -d --no-deps --force-recreate --wait backend websocket scheduler worker-short worker-long
docker compose --env-file .env up -d --no-deps --force-recreate --wait frontend
docker compose --env-file .env exec -T backend bench --site panel-a.localhost clear-website-cache
docker compose --env-file .env exec -T backend bench --site panel-b.localhost clear-website-cache
cd ../..
python3 infrastructure/scripts/panel-lab.py smoke
```

Only for the already prepared and successfully provisioned synthetic lab. Check status and the workspace identity before running; preserve the existing volumes and passwords. Do not prepare, provision or reset the Sites again. If a Site is incomplete, inspect it instead of forcing adoption. The Image build is necessary because the local app is copied into the derivative, not bind-mounted. Existing logged-in Administrators can open http://panel-a.localhost:8094/shopono-merchant after login. If the guest smoke now fails, inspect the HTTP status privately instead of weakening security.

