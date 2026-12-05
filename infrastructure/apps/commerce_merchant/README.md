# Shopono Merchant foundation

Optional native tenant-side Frappe application, not installed into the existing merchant image or existing Sites. Requires the pinned Frappe/ERPNext/Webshop/Payments/Builder baseline and server scripts disabled. No custom commerce tables, paid dependencies, server scripts, cross-Site credentials or platform role grants.

- `/shopono-merchant`: System User with native Sales/Stock role (or trusted tenant Administrator), permission-aware recent records and native Desk links.
- `/shopono-account`: Customer Website User only, native storefront/cart/orders/invoices/profile links. The native portal controls document access. No account creation or checkout implementation.
- Both routes use the current Frappe Site and session, deny platform roles, and disable page caching.

For a **fresh disposable merchant Bench only**, make this app available at `apps/commerce_merchant`, install it into the Bench environment (editable pip install) and add its name to that Bench's `sites/apps.txt` if not already present. Then run `bench --site <synthetic-site> install-app commerce_merchant` and `bench --site <synthetic-site> migrate`. Do not run these commands against existing Shopono volumes or the platform/Shop lab. The current merchant Docker image does not contain this app; native packaging/image integration and installation acceptance are pending. Do not disable CSRF or enable server scripts.

Use native ERPNext Users/Roles and Contact/Customer linking on the disposable Site. No owner identity handoff or customer invitation is automated. Test both authorized and denied users and each native link. See the [panel foundation runbook](../../../document/panel-foundation.md).
