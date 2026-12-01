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

## Updated product gates
Phase 1 includes isolated Frappe Shop vs Webshop assessment. Run phase-zero runtime gates first or in parallel in separate environments. Then require successful theme switch/return, draft/publish and least-privilege merchant test before engine selection. Phase 3 control plane must implement central registry and audited lifecycle; Phase 4 merchant dashboard; Phase 5 theme engine acceptance before Iran integrations. See [theme engine](theme-engine.md) and [control plane](control-plane.md).
