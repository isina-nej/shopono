# Super-admin and control plane

## Implemented MVP v0.1.0 (runtime unverified)
Native Frappe application at infrastructure/apps/commerce_platform. Dedicated Frappe-only Site platform-dev.localhost and independent MariaDB/Redis/volumes/network (project shopono-platform-dev, loopback 8092). Uses a lightweight derivative of the previously built local Shop lab image; only frappe and commerce_platform are installed in the platform Site, and Bench server scripts are explicitly disabled. No cross-Site DB access, no Docker socket in web containers. No merchant data in central DB.

| Native DocType | Fields / constraints |
|---|---|
| Shopono Tenant | Site hostname unique, display name, status |
| Shopono Provisioning Job | unique tenant, job status, attempt, sanitized result |
| Shopono Audit Event | tenant, job, actor, action, attempt, native creation timestamp |

Platform Owner and Platform Operator are separate roles. Both have read/report/select access to native lists/forms and permission to queue a request; only Owner retries failed jobs. No create/write/delete/share grants on these DocTypes. Trusted Administrator assigns roles through Frappe Users; no implicit grant to merchants. Administrator is trusted and can bypass ordinary permissions, so audit is append-only for ordinary roles, not cryptographic or DBA-proof.

Native Desk Page Shopono Super Admin displays counts, recent jobs, links to DocType forms/lists, request dialog and Owner retry. Server-side role/site/config guards apply to every web API. Non-whitelisted local Administrator-only functions inspect/claim/finish/fail. DB row locking and unique reservation protect job transitions. No password in platform DB or API.

## Local setup
Existing lab image shopono/shop-lab:fb328208 required. No rebuilding the heavy base image if it is already present. Reserve project shopono-platform-dev and port 8092 for this dev environment. From repository root:
```bash
python3 infrastructure/scripts/platform-dev.py prepare
python3 infrastructure/scripts/platform-dev.py build
python3 infrastructure/scripts/platform-dev.py start
python3 infrastructure/scripts/platform-dev.py status
```
Open http://platform-dev.localhost:8092/desk/shopono-platform after login as Administrator (complete Frappe initial setup if prompted); alternatively search Shopono Super Admin in Desk. Strong unique platform admin password entered privately. Build includes app code through editable Python install; new image and app installation not yet exercised. Existing workspace is never overwritten; when restarting existing Site, password prompt does not reset existing password. Stop using platform-dev.py stop, preserving volumes. No public bind.

## Request and execute
Use Desk Request store (e.g. fashion-test). This only reserves name and queues a job. Open job details and copy its name. For real creation, separately prepare and run the existing phase-zero Webshop merchant stack with its own .env, shopono/commerce:16.61.0-1 image and loopback port 8090; use updated provision.py from this branch. See [infrastructure README](../infrastructure/README.md). Never target Shop lab or platform Bench.
```bash
python3 infrastructure/scripts/platform-dev.py provision --job JOB_ID --merchant-dir infrastructure
```
Explicit local operator prompt for new merchant Administrator password. Bridge validates project/image/ports/volumes/network, checks server scripts disabled, claims job, invokes existing provisioner under filesystem lock with REQUIRE_NEW, verifies readiness marker, distinct configured DB name/user among other Sites on that Bench, installed apps and HTTP ping. Records success/failed attempt through local CLI. This is config/readiness verification, not authenticated cross-tenant DB grant proof. No auto-adoption of existing Site; if partial Site or failed final acknowledgment remains, stop and reconcile manually; retry does not remove existing data. Running jobs interrupted by host failure require manual reconciliation. No auto-retry or worker lease expiry yet.

```mermaid
stateDiagram-v2
  [*] --> Requested
  Requested --> Provisioning: operator claims
  Provisioning --> Provisioned: verified local readiness
  Provisioning --> Failed: local error
  Failed --> Requested: owner retries
```

## Remaining product requirements
Merchant Owner/Staff and Support with scoped audit; public domain routing/verification; active/suspended lifecycle tied to real access; subscriptions/plans; theme catalog and per-tenant customization; backups/restores; automatic background execution with constrained service identity and reconciliation; authenticated negative isolation tests; Shop engine security evaluation. Do not simulate suspension or activation by changing a status field only. Do not expose platform API or host bridge publicly. Shop remains experimental on separate single-Site Bench.

## Updated runtime evidence
The user successfully built and installed v0.1.0, ran migrate, and logged in on the independent platform Site (baseline 23678f5). The earlier runtime-unverified statement is superseded for bootstrap only; no verified two-store job/role execution yet. A1 uses an exact installed-app allowlist, preclaim provisioning-script checks and captured/sanitized subprocess results. The host bridge accepts an explicit platform workspace so the B1 script can reuse the existing installation. New source changes tested in offline CI only until local report arrives. See [A1/B1](a1-b1.md).

## B1 native acceptance evidence (2026-12-04)
User-reported third B1 run on 2026-12-04 at 61c8a72: all seven executed checks PASS (offline, platform model, installed apps/scripts, HTTP ping, anonymous denial, five Shop apps/six routes, three native Frappe tests on fresh isolated scratch DB). Scratch project shopono-a1-test-d226ab7c stopped with volumes preserved. Merchant negative database isolation SKIP; two real merchant jobs and cross-database read denial remain pending. Initial host bench command was unavailable as expected; Bench runs inside Docker. CI run 47217799531 completed successfully. These native tests exercise transactional lifecycle and role boundaries on the scratch DB, not actual external provisioning or all authenticated HTTP/file/session isolation. Next gate: verify phase-zero Webshop stack on 8090 in its actual workdir; do not adopt old volumes or use Shop lab as merchant baseline.

## Merchant derivative bootstrap evidence (2026-12-04)
User-reported 2026-12-04 local run at 61d9b11: --from-shop-lab fetched Webshop 5d14c61f4a771587ebdc0b6a1fec2c8921cf60bf, built derivative in 7.9s and passed Webshop asset/app inventory validation in the post-build network-disabled container. Merchant image shopono/commerce:16.61.0-1 manifest list sha256:acded69da0b70bbcb4c214adc8cb52ab3abd207a76e6d6a4d11995233f3515a8. Fresh shopono-phase-zero network and four named volumes created. Compose up succeeded: configurator exited 0, nine permanent services running; MariaDB, Redis cache/queue, backend, frontend and websocket report healthy, workers/scheduler running. Frontend bound 127.0.0.1:8090. CI 47227503325 passed. This proves local derivative build and stack bootstrap, not canonical clean image build, Site install, actual scheduler execution or tenant database isolation. No merchant Site or job creation yet established. Next run --provision-pair from the A1 checkout against this exact infrastructure workdir, with two separate private strong Administrator passwords. No full image rebuild or native-test retry required. Do not retry blindly after partial provisioning failure.

## First merchant provisioning and pair resume (2026-12-04)
User-reported pair run at 2505a03: six prerequisite checks passed; synthetic A a1-dbdaa50fa0-a.localhost, job ngu3hgi370, was provisioned and verified. B password prompt then ValueError before B request was reported; consistent with password validation failure (exact reason unknown; do not request password). No cross-DB isolation result. Added explicit --resume-job with --provision-pair, verifies specified successful synthetic A job, exact app inventory and ping before creating only a new B. No adoption, reinstallation or password reset of A. Invalid password prompts repeat with fixed safe guidance; fresh runs collect both distinct passwords before creating either Site. On resume user must choose B password distinct from existing A; existing secret is not requested or checked. If B request/provisioning has already been attempted in a later run, inspect and reconcile before creating another B. Prior native tests remain passed.

## Two-merchant acceptance evidence (2026-12-04)
User-reported local acceptance at 8f709c3 on 2026-12-04: 10 PASS, 0 FAIL, 1 SKIP (native tests previously passed on 61c8a72). Six baseline checks passed. Existing synthetic A a1-dbdaa50fa0-a.localhost (job ngu3hgi370) verified; new synthetic B a1-198a66018f-b.localhost (job v7hvldimtk) requested, provisioned and verified. Both operator jobs succeeded. DB probe using actual per-Site credentials confirmed distinct database names and users, own SELECT works and cross-database SELECT is denied by MariaDB in both directions. CI 47230074053 passed. A1-01 through A1-06 have local user-reported evidence; A1-07/08 remain open. No full production security certification: write/other SQL grants, authenticated HTTP, sessions, cache, private files, role escalation, merchant-safe Builder and Shop checkout/theme preservation remain unverified. Merchant derivative remains development-only, not clean canonical production image. Provisioning is explicit host-operator driven, not an unattended worker. Preserve both synthetic Sites/jobs and volumes; do not rerun --provision-pair for these Sites. Next implementation sprint: constrained provisioning worker and leases/reconciliation, merchant ownership and suspension, authenticated isolation tests. No change to main.

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.

## Local six-phase acceptance evidence — 2026-12-04
User report at 3b965d2: 58 infrastructure tests + 4 policy tests all OK; context.py --check verified 110 source files, 11 routes, 27 pack entries; native Compose and nginx passed. Seven A1 checks passed, including six native Frappe lifecycle/role/plan/theme/owner tests on fresh isolated scratch project shopono-a1-test-0b02f039; scratch stopped and volumes preserved. Separate tenant-security run: exact app inventory, ping, home and Webshop catalog passed on both existing synthetic merchant Sites; actual database accounts own SELECT and cross SELECT denied; cross INSERT/UPDATE/DELETE zero-row statements denied in both directions. Authenticated session isolation SKIP because distinct non-admin test users not prepared. Full file/cache/session isolation, all SQL privileges, live worker provisioning and existing platform migration remain unverified. Next local step: read-only worker queue inspection; no --apply or --watch until reviewed. Do not rebuild or recreate successful Sites. The 30-task checklist states remain 1 source-verified, 1 CI-passed, 12 partial and 16 pending because the broader acceptance gates remain open.
