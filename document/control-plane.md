# Super-admin and control plane (proposed, not implemented)

Dedicated platform Site/database stores registry metadata, not merchants' product/order/customer records. Each merchant Site has its own DB credentials and files. One shared application codebase across eligible Sites; deployment groups may be added for isolation.

## Roles
Platform Owner: platform configuration, operator roles, plan/theme catalog and tenant lifecycle. Platform Operator: limited provisioning/health and backup jobs. Support: time-limited, tenant-scoped, audited access with reason. Merchant Owner: own store configuration and staff roles, no platform privileges. Merchant Staff: explicit commerce/appearance permissions. Shopper: public store and own records only.

## Planned models
Tenant (stable UUID, unique Site/host, deployment group, lifecycle state, owner ref), Domain (normalized unique hostname, verification), Plan/Subscription, Provisioning Job (idempotency key, state, attempt, error summary), Theme Catalog (version, checksum, eligibility), Audit Event (actor, tenant, action, result, timestamp), Backup metadata. No plaintext DB root/merchant credentials in metadata.

## Lifecycle and isolation
Register -> validate/reserve -> queued provision -> create independent Site DB -> install engine -> assign least-privilege merchant -> health check -> active. Failure recorded and reconciled; suspend routing and access with explicit semantics, no automatic deletion. Restore and migrations are privileged operator jobs. No Docker socket in public app; separate local worker boundary with constrained arguments, audit and idempotency.

## MVP acceptance
Create two independent stores; central list/status/health without reading customer data; suspend/reactivate only target; prove no merchant can enumerate or operate on another tenant or platform. Verify role authorization on server, not just UI. Support access must be short-lived, attributable and revocable. Central interface cannot claim tenant isolation until real DB and negative access tests pass.
