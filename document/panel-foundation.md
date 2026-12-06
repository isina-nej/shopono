# Three-panel foundation — first implementation increment

Source baseline: 38ca209, topic branch development/three-panel-foundation. This is a staged implementation, not a fully functioning SaaS or a production approval.

## Existing and added functionality

- Platform: keep the existing native Frappe Desk page and transaction boundaries. Overview adds at most 30 recent tenant onboarding summaries and draft plan/theme counts. It returns an identity-reserved boolean rather than owner email, and never reports an activated account merely because an email has been reserved. Existing role guard remains.
- Merchant: optional separate commerce_merchant app. Its /shopono-merchant route checks actual local Frappe Site/apps, disabled server scripts, authenticated enabled user and System User with native Sales/Stock role (or trusted tenant Administrator). The page uses frappe.has_permission and get_list for at most five recent names per fixed DocType, and native Desk links. It never uses get_all, ignores permissions or selects a tenant from the URL.
- Customer: /shopono-account requires an enabled Customer Website User and excludes merchant/Desk/platform roles. Native /all-products, /cart, /orders, /invoices and /me links, no duplicate order database or unrestricted record reads. Both pages are marked non-cacheable. Frappe/ERPNext permission enforcement for native destinations still requires live acceptance.

## Decision and security boundary

Use native Frappe portal pages rather than a second authentication stack or static Next.js mock. Do not install commerce_platform into merchant Sites; do not install commerce_merchant into platform or Shop lab. Do not grant roles on the basis of an email reservation. No app is added to existing merchant images or installed Sites automatically. Existing shared merchant Bench must keep server scripts disabled. The current native merchant roles are an initial coarse gate, not a finalized staff permission matrix. Existing Administrator remains trusted, not a normal merchant account.

## Runtime gate (pending)

First use a fresh, disposable merchant Bench with pinned dependencies, never the existing A1 synthetic stores or volumes for schema changes. See [app readme](../infrastructure/apps/commerce_merchant/README.md). Install the app only there. Prepare two synthetic Sites, distinct System Users with Sales or Stock roles, and distinct Customer Website Users with native Customer/Contact relationships. Verify both same-Site success and role/Guest denial, replay of each session cookie on the other Site, absence of cached personalized pages after logout, direct native order/invoice/document/file access denied to other customers, and actual native test checkout. Compare authorized native list results against the dashboard. No real payment credentials. Verify the page route and every native destination; no claims before execution.

Platform: on a fresh isolated A1 platform instance run the existing native test runner with --native-tests; it now includes an onboarding overview test. Use check.sh and context.py --check for offline gates. Existing local evidence remains historical. Tests do not establish native installation or HTTP rendering.

Upstream references: [portal pages](https://docs.frappe.io/framework/user/en/portal-pages), [permissions](https://docs.frappe.io/framework/user/en/basics/users-and-permissions), [database API](https://docs.frappe.io/framework/user/en/api/database), [customer portal](https://docs.frappe.io/erpnext/customer-portal). No copied upstream source or paid dependencies.

## Next milestones

1. Reproducible optional merchant image and native installation tests; distinct authenticated users, cross-site sessions and same-site customer record denial.
2. Controlled owner invitation/account handoff and audit; least-privilege merchant role profiles with tested user/field permissions.
3. Catalog/order/inventory actions and native checkout acceptance; persistent theme draft/publish and safe switch.
4. Subscriptions, domain/SSL, backup/restore, localization and payment sandbox. No fake activation or payment.

## Isolated local launcher (implementation added)
From repository root, with the existing local `shopono/commerce:16.61.0-1` image and Docker available:

```bash
python3 infrastructure/scripts/panel-lab.py prepare
python3 infrastructure/scripts/panel-lab.py build
python3 infrastructure/scripts/panel-lab.py start
python3 infrastructure/scripts/panel-lab.py smoke
```

Prepare exclusively creates a private ignored workspace. Build derives from the existing merchant image without changing its tag; pip may need network for build requirements. Start privately prompts for two distinct synthetic Administrator passwords, creates only panel-a.localhost and panel-b.localhost in the lab project, and retains volumes on stop. Do not copy any existing Site config. If either Site is incomplete, inspect/reconcile; do not force or delete. Port 8094 must be free. Existing A1 and Shop lab are unaffected. For authenticated acceptance, create four distinct synthetic non-admin accounts using native Users and roles (Sales User or Stock User for merchant; Website User with Customer role and native Customer/Contact association for customer) in the two lab Sites. Then run `python3 infrastructure/scripts/panel-lab.py smoke --sessions` and enter credentials privately. The probe verifies role-specific routes and cross-Site replay denial; same-Site document-level authorization, private files and purchase flow still need separate tests. Actual runtime has not been exercised by the assistant. Use `python3 infrastructure/scripts/panel-lab.py stop` to stop without volume deletion.

## Panel lab startup recovery — 2026-12-06
User local main 751c311: source map passed (252 files), lab prepare and derivative image/import checks succeeded. MariaDB and both Redis services healthy; configurator exited 0. Start then raised TypeError before either provisioner call: call(work, env, ..., env=...) bound the wrapper's env parameter twice. Renamed the wrapper identity parameter to lab_env, keeping the child process environment separate and preserving all guards. Added full start-path mock regression through the real wrapper, verifying distinct private password environments and final service startup; added stop-on-provision-failure regression with sanitized Site-stage diagnostics. No image, Compose, generated workspace, DB, volume, password rules or dependency changes. Resume from the same existing worktree/workspace with corrected host script: start, then smoke only if start succeeds. Do not prepare/build again or delete volumes. Native Site creation and panel HTTP acceptance still pending. Frappe update notification is unrelated; keep pinned versions. Topic branch only; no main merge/deploy in this fix.

## Dedicated merchant admin UI — 2026-12-06
User requested professional UI/UX only, preserving existing merchant capabilities and merging to main. The existing /shopono-merchant route now has a dedicated Persian RTL full-width layout, responsive navigation, four permission-filtered recent-record modules, honest bounded counts, accessible empty states, quick actions and local record search. Native ERPNext list/form destinations and Desk fallback remain; no synthetic KPI, chart, subscription, new commerce API or role grants. Frappe v16.61.0 TemplatePage normalizes hyphens to underscores when locating Python controllers; both merchant and customer controllers renamed to match, keeping their code and no-cache guard unchanged. This corrects a source-discovery defect; native HTTP authorization remains a live acceptance gate. The earlier panel-lab startup fix is included to preserve the user-tested local launcher. User reported reaching the login page on the local lab; authenticated access and full smoke output have not been independently confirmed. Added offline controller discovery and role regression plus a separate synthetic Jinja/Chromium workflow; test-only dependencies, no new production dependency. See [merchant admin UI](merchant-admin-ui.md). No schema, DB, existing volumes, customer design, platform design or manual deployment changes.
