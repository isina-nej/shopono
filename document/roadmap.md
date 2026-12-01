# Delivery roadmap

Proposed sequence, not a committed schedule. Do not infer completion from this plan.

| Phase | Deliverable | Exit gate |
|---|---|---|
| 0 | Fix Compose, configurator, scripts, frontend, readiness, pins | R1/R2 and static checks |
| 1 | Bootstrap platform and two independent merchant Sites with commerce apps | R3/R4 |
| 2 | Tenant security and storefront flow | R5/R6 |
| 3 | commerce_platform registry, jobs, lifecycle, domain routing, operator UX | R8 and audit tests |
| 4 | Merchant onboarding, streamlined catalog/order UI, templates | real end-to-end synthetic user journey |
| 5 | commerce_iran localization, payments, shipping, SMS | provider sandbox and currency/replay tests |
| 6 | backups, migrations, monitoring, CI, commercial readiness | R7, load/security and incident drills |

Start with INF-01/02/03 and SEC-01/02 in [status](status.md). Keep changes small, reviewable and tied to acceptance evidence. Phase 0 is not complete at baseline.

Decision gates: after Phase 1 evaluate native Webshop + Builder UX; only then decide whether a separate frontend is needed. After first real usage evaluate resource quotas and multiple deployment groups. Before distribution decide licensing.
