# Delivery roadmap

| Phase | Deliverable | Exit gate / status |
|---|---|---|
| 0 | Fix Compose, configurator, scripts, frontend, readiness, pins | code implemented; 12 offline/mock tests passed; R1/R2 and native Compose still open |
| 1 | Bootstrap platform and two independent merchant Sites with commerce apps | R3/R4 |
| 2 | Tenant security and storefront flow | R5/R6 |
| 3 | commerce_platform registry, jobs, lifecycle, domain routing, operator UX | R8 and audit tests |
| 4 | Merchant onboarding, streamlined catalog/order UI, templates | real synthetic user journey |
| 5 | commerce_iran localization, payments, shipping, SMS | sandbox and currency/replay tests |
| 6 | backups/restore automation, migrations, monitoring, CI, commercial readiness | R7, load/security and incident drills |

Next action: run clean isolated Docker build and runtime gates. Do not migrate old volumes first. Fix any discovered incompatibility in topic branch; record actual app/image versions. Phase 0 cannot be declared fully accepted until R1/R2 pass. Do not start production/public ingress before appropriate security controls.

## Parallel A3 track
See [A3 roadmap](frontend/roadmap.md). Research and initial commercial prototype committed independently from A1; actual catalog, operations Site, customer identity, payments, provisioning and B3 visual acceptance remain future gates.
