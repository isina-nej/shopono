# Shopono Merchant foundation

Optional native tenant-side Frappe application, not installed into the existing merchant image or existing Sites. Requires the pinned Frappe/ERPNext/Webshop/Payments/Builder baseline and server scripts disabled. No custom commerce tables, paid dependencies, server scripts, cross-Site credentials or platform role grants.

- `/shopono-merchant`: System User with native Sales/Stock role (or trusted tenant Administrator), permission-aware recent records and native Desk links.
- `/shopono-account`: Customer Website User only, native storefront/cart/orders/invoices/profile links. The native portal controls document access. No account creation or checkout implementation.
- Both routes use the current Frappe Site and session, deny platform roles, and disable page caching.

For a **fresh disposable merchant Bench only**, use the isolated panel-lab launcher from repository root:

```bash
python3 infrastructure/scripts/panel-lab.py prepare
python3 infrastructure/scripts/panel-lab.py build
python3 infrastructure/scripts/panel-lab.py start
python3 infrastructure/scripts/panel-lab.py smoke
```

The local merchant base image must already exist. The derivative image, random Compose project, named volumes, fixed two-host allowlist and loopback port 8094 are independent of existing stacks. Build and live installation remain unverified. Do not disable CSRF or enable server scripts. Do not migrate existing Shopono volumes.

Use native ERPNext Users/Roles and Contact/Customer linking on the disposable Site. No owner identity handoff or customer invitation is automated. Test both authorized and denied users and each native link. See the [panel foundation runbook](../../../document/panel-foundation.md).
