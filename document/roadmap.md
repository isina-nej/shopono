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

## Progress update
Shop lab user-reported build, installation, basic routes and theme switch/return passed (S1 and partial S2/S4). Native platform MVP code now implemented in parallel with unresolved commerce evaluation. Next: isolated platform build/install and end-to-end job test with two synthetic tenants on Webshop baseline; verify actual permissions/DB isolation. Subsequent phases add merchant-safe theme editing, lifecycle actions, plans/domains and subscriptions.

## A1/B1 checkpoint
Sprint 1 stabilization: source implementation complete; local acceptance pending. Gates: previous runtime evidence recorded, offline CI, read-only smoke/guest checks, fresh native role/lifecycle tests, two actual merchant Sites and bidirectional DB denial. Then implement controlled background worker, explicit merchant ownership and crash recovery. Do not mark A1 complete or choose Shop engine until required runtime gates pass. See [A1/B1](a1-b1.md).

## B1 native acceptance evidence (2026-12-04)
User-reported third B1 run on 2026-12-04 at 61c8a72: all seven executed checks PASS (offline, platform model, installed apps/scripts, HTTP ping, anonymous denial, five Shop apps/six routes, three native Frappe tests on fresh isolated scratch DB). Scratch project shopono-a1-test-d226ab7c stopped with volumes preserved. Merchant negative database isolation SKIP; two real merchant jobs and cross-database read denial remain pending. Initial host bench command was unavailable as expected; Bench runs inside Docker. CI run 47217799531 completed successfully. These native tests exercise transactional lifecycle and role boundaries on the scratch DB, not actual external provisioning or all authenticated HTTP/file/session isolation. Next gate: verify phase-zero Webshop stack on 8090 in its actual workdir; do not adopt old volumes or use Shop lab as merchant baseline.
