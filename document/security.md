# Security and tenancy

Local implementation plus threat model; not a penetration-test certification.

Public browser -> local nginx -> Site context -> Site DB and files. Only loopback frontend is published; operator-only provisioner uses DB root while backend/workers do not receive it. Local Docker administrators can inspect container environments and command arguments, and are trusted. Never mount Docker socket into web application or expose provisioner as API.

| Threat | Phase-zero change | Remaining evidence |
|---|---|---|
| Host/header confusion | strict *.localhost host, readiness marker, overwrite Site header, strip forwarded host | real Frappe request and authenticated isolation |
| Cross-Site data | independent Bench new-site intended | prove distinct DB users/data, sessions and roles |
| Private file leaks | internal protected route, per-Site public lookup, active content attachment | authenticated private file access checks |
| Credential exposure | random private .env, operator-only root, password validation | production secret manager and credential rotation |
| Shell injection | strict hostname, argument arrays, no user-controlled shell | malicious inputs and end-to-end tests |
| Provisioning race | flock, no force, fail closed for incomplete Site | failure reconciliation and concurrency test |
| Resource exhaustion | readiness and restart policies | quotas, rate limits and job fairness |
| Payment replay | planned | signature/idempotency and amount/currency tests |
| Data loss | manual Bench backup wrapper | encrypted off-host copy, restore drill and schedule |
| Supply chain | verified app refs | image digest, package pinning and scanning |

Real Nginx tested against synthetic files and mock upstream: unknown Host and incomplete Site rejected, forged Site header overwritten, forwarded Host removed, original port preserved, protected external URL denied, Site-specific public files and shared assets returned, active SVG attachment. This does not prove complete tenant isolation or live Frappe authentication.

Never commit .env, site configs, keys, database dumps, backups or customer data. Do not paste expanded Compose configs. No public TLS or domain management implemented; loopback-only by design.

## Frappe Shop evaluation boundary
Upstream Shop uses safe_exec, enabled through common_site_config (Bench-wide), and Builder Page has editable Python/HTML fields for Website Manager/System Manager. Do not equate Shop Manager with a safe page editor; test permissions at API and field level. A dedicated single-site lab may enable server scripts using synthetic data, but the normal shared Bench must not. Never enable ignore_csrf for deployment. No real payment credentials. Merchant role must not create/modify Python scripts or bypass data-bound components; unresolved is a release blocker.

## Native control plane
Frappe-only platform Site, server scripts disabled, role checks and read-only native DocTypes, API methods limited to request/retry/overview. Non-whitelisted operator methods reject HTTP request context and non-Administrator. Privileged host bridge uses explicit local Docker operator, never web shell. Fixed local target project, app image, volume/network and port checks; strict hostname and no automatic adoption under provisioning lock. No plaintext secrets in registry/audit. This verifies configured DB identifiers, not actual GRANTs or negative authorization. Trusted Administrator/host DBA can bypass audit/permissions. No public deployment, role escalation test, job crash reconciliation, or production secret handling yet.

## A1 security additions
Control plane installed apps restricted to frappe and commerce_platform (during before_install, frappe alone is allowed); server scripts disabled. Bridge refuses incompatible provisioning script before job claim and captures secret-bearing subprocess output. B1 requires Docker Compose working-directory label match before mutating existing environments, explicit opt-in synthetic Site creation, and validates DB read access using actual per-Site accounts in both directions. HTTP denial requires 401/403, not a generic validation error. Native role tests check access boundaries; they have not been run on the user system yet. Full negative tests for write grants, file access, authenticated HTTP, sessions/cache and Shop Builder scripting remain release blockers.

## Two-merchant acceptance evidence (2026-12-04)
User-reported local acceptance at 8f709c3 on 2026-12-04: 10 PASS, 0 FAIL, 1 SKIP (native tests previously passed on 61c8a72). Six baseline checks passed. Existing synthetic A a1-dbdaa50fa0-a.localhost (job ngu3hgi370) verified; new synthetic B a1-198a66018f-b.localhost (job v7hvldimtk) requested, provisioned and verified. Both operator jobs succeeded. DB probe using actual per-Site credentials confirmed distinct database names and users, own SELECT works and cross-database SELECT is denied by MariaDB in both directions. CI 47230074053 passed. A1-01 through A1-06 have local user-reported evidence; A1-07/08 remain open. No full production security certification: write/other SQL grants, authenticated HTTP, sessions, cache, private files, role escalation, merchant-safe Builder and Shop checkout/theme preservation remain unverified. Merchant derivative remains development-only, not clean canonical production image. Provisioning is explicit host-operator driven, not an unattended worker. Preserve both synthetic Sites/jobs and volumes; do not rerun --provision-pair for these Sites. Next implementation sprint: constrained provisioning worker and leases/reconciliation, merchant ownership and suspension, authenticated isolation tests. No change to main.

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.

## Local six-phase acceptance evidence — 2026-12-04
User report at 3b965d2: 58 infrastructure tests + 4 policy tests all OK; context.py --check verified 110 source files, 11 routes, 27 pack entries; native Compose and nginx passed. Seven A1 checks passed, including six native Frappe lifecycle/role/plan/theme/owner tests on fresh isolated scratch project shopono-a1-test-0b02f039; scratch stopped and volumes preserved. Separate tenant-security run: exact app inventory, ping, home and Webshop catalog passed on both existing synthetic merchant Sites; actual database accounts own SELECT and cross SELECT denied; cross INSERT/UPDATE/DELETE zero-row statements denied in both directions. Authenticated session isolation SKIP because distinct non-admin test users not prepared. Full file/cache/session isolation, all SQL privileges, live worker provisioning and existing platform migration remain unverified. Next local step: read-only worker queue inspection; no --apply or --watch until reviewed. Do not rebuild or recreate successful Sites. The 30-task checklist states remain 1 source-verified, 1 CI-passed, 12 partial and 16 pending because the broader acceptance gates remain open.
