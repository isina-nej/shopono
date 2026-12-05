# Shopono development TODO

Current review: 2026-12-04; consolidated main `ee04459` (prior synchronization evidence).

Canonical machine-readable checklist: [six-phase-gates.json](six-phase-gates.json). This human-readable view is a snapshot, not an independent source of truth. Completed source integration does not mean release readiness.

**Progress:** 1 source-scoped verified, 1 runtime-verified (one-shot worker only), 12 partial, 16 pending. Integrated local suite: 88 passed, 2 intentional skips. Release and full security gates remain open.

## Next acceptance gates (P0)

- [x] Consolidated main offline checks, public frontend production static export and Chromium desktop/mobile E2E: 88 tests passed; 2 intentional skips.

- [x] Fresh native Frappe scratch acceptance: 6 tests passed, including plan/theme/owner tests.
- [x] Storefront smoke and bidirectional SELECT/zero-row INSERT/UPDATE/DELETE denial passed on both existing synthetic stores.
- [ ] Prepare two distinct non-admin merchant accounts and run authenticated session replay and remaining file/cache/role probes.
- [x] Corrected read-only worker queue inspection: explicit [] at 0e4092a.
- [x] Targeted Worker regression suite: 9/9 passed; dedicated synthetic Job 640rgref4d verified as sole queued request.
- [x] One-shot worker --apply for job 640rgref4d succeeded; queue empty afterward.
- [ ] Independently verify third-tenant grants, duplicate prevention and crash recovery before continuous worker mode.
- [ ] Review recovery/fencing, account delivery, real suspension and theme security before public onboarding.

## Phase 1 — SaaS core

| ID | Task | State | Next action |
|---|---|---|---|
| P1-1 | Worker and automatic provisioning | Verified runtime (one-shot scope) | Perform read-only third Site audit and repeat empty-queue inspection; test explicit job fencing, reconciliation and duplicate prevention before enabling watch. |
| P1-2 | Retry timeout reconciliation and recovery | Partial | Implement worker lease/fencing, explicit reconciliation and crash/timeout tests before automatic mutation retries. |
| P1-3 | Merchant ownership and account delivery | Partial | Create least-privilege merchant account, secure invitation and role/access tests; retain audited identity reservation. |
| P1-4 | Real suspend and reactivate | Pending | Implement real routing/access gate; test suspend/reactivate without destroying data. |
| P1-5 | Tenant security | Partial | Prepare two distinct least-privilege synthetic merchant users; run session replay, private file/cache and role boundary tests. Do not repeat passing SQL probes unless source/environment changes. |

## Phase 2 — Commerce and themes

| ID | Task | State | Next action |
|---|---|---|---|
| P2-1 | Final Shop vs Webshop choice | Pending | Evaluate Shop vs Webshop using checkout, merchant-safe editor, theme retention, migrations and security gates; document ADR. |
| P2-2 | Product and completed order | Pending | Create synthetic product/stock/price and complete checkout; verify ERPNext order and totals. |
| P2-3 | Safe merchant Builder | Pending | Define least-privilege merchant editor and reject arbitrary executable scripts at UI/API level. |
| P2-4 | Preserve edits on switch | Partial | Edit theme A, switch B, return A; verify saved changes and business data unchanged. |
| P2-5 | Draft preview publish rollback | Partial | Implement versioned tenant-local theme revisions, draft preview, publish and rollback; test access and failure atomicity. |

## Phase 3 — Merchant experience

| ID | Task | State | Next action |
|---|---|---|---|
| P3-1 | Merchant dashboard | Pending | Create simplified merchant UI on top of native Frappe/ERPNext with verified role-scoped access. |
| P3-2 | Product order customer management | Partial | Run authenticated product, inventory, order and customer workflows on synthetic data. |
| P3-3 | Merchant onboarding | Partial | Implement invited merchant user, scoped roles and onboarding flow; verify no platform rights. |
| P3-4 | Theme select and customize | Pending | Implement structured safe visual customization using selected engine and versioned tenant data. |
| P3-5 | Brand and domain | Pending | Implement tenant brand settings and verified custom-domain ownership/routing. |

## Phase 4 — Commercial SaaS

| ID | Task | State | Next action |
|---|---|---|---|
| P4-1 | Connect A3 to backend | Partial | Implement authenticated backend boundary and real A3 customer flow; no browser-side platform credentials. |
| P4-2 | Customer signup and account | Pending | Implement customer signup/verification/account and scoped authorization. |
| P4-3 | Plans and subscriptions | Partial | Implement active plans, subscription lifecycle and enforced entitlements; draft registry remains non-commercial. |
| P4-4 | Payment and invoice | Pending | Choose authorized provider, implement sandbox payment verification/idempotency and invoice flow. |
| P4-5 | Purchase and automatic provisioning | Pending | Connect verified payment/approved order to idempotent provisioning and merchant handoff. |

## Phase 5 — Iran localization

| ID | Task | State | Next action |
|---|---|---|---|
| P5-1 | commerce_iran implementation | Partial | Integrate commerce_iran as a real Frappe app in dedicated test image and verify install/migrate. |
| P5-2 | Jalali toman and Persian | Partial | Add Jalali/date/RTL and verified ledger/display integrations; preserve exact IRR arithmetic. |
| P5-3 | Iran payment gateway | Pending | Select authorized Iranian payment provider; implement verified sandbox callbacks and reconciliation. |
| P5-4 | SMS and shipping | Pending | Select shipping/SMS providers and implement sandbox integrations, retries and data minimization. |
| P5-5 | Persian storefront templates | Pending | Create Persian merchant storefront themes; validate responsive RTL, checkout and accessibility. |

## Phase 6 — Release

| ID | Task | State | Next action |
|---|---|---|---|
| P6-1 | Integrate development branches | Verified source, local synchronization and integrated acceptance | Keep verified main baseline; retain automated checks and review remaining backend production image, authenticated tenant security, recovery and release gates. Visual review on actual devices remains separate. |
| P6-2 | Canonical production build | Pending | Build canonical pinned production image and test install/upgrade independently of local derivative. |
| P6-3 | Domain and TLS | Pending | Implement verified domains and TLS renewal in isolated staging. |
| P6-4 | Backup and restore | Partial | Run independent encrypted backup/restore drill with synthetic tenant and verify data/file integrity. |
| P6-5 | Monitoring load and security audit | Pending | Implement metrics/alerts, load test, security review and incident drill before release. |

## Evidence and boundaries

- [Backend CI](https://github.com/isina-nej/shopono/actions/runs/47235758553) and [frontend CI](https://github.com/isina-nej/shopono/actions/runs/47235758545): success for reviewed source.
- [A1 local acceptance](a1-b1.md): prior real database read denial and provisioning.
- [Execution runbook](six-phase-execution.md): safe local acceptance commands.
- Local user-reported acceptance at 3b965d2: 58 infrastructure and 4 policy tests, 6 native Frappe tests, 7 A1 acceptance checks and 3 tenant security checks passed. Session probe skipped. No main merge, deploy, active platform schema migration or live payment authorization.

## Local six-phase acceptance evidence — 2026-12-04
User report at 3b965d2: 58 infrastructure tests + 4 policy tests all OK; context.py --check verified 110 source files, 11 routes, 27 pack entries; native Compose and nginx passed. Seven A1 checks passed, including six native Frappe lifecycle/role/plan/theme/owner tests on fresh isolated scratch project shopono-a1-test-0b02f039; scratch stopped and volumes preserved. Separate tenant-security run: exact app inventory, ping, home and Webshop catalog passed on both existing synthetic merchant Sites; actual database accounts own SELECT and cross SELECT denied; cross INSERT/UPDATE/DELETE zero-row statements denied in both directions. Authenticated session isolation SKIP because distinct non-admin test users not prepared. Full file/cache/session isolation, all SQL privileges, live worker provisioning and existing platform migration remain unverified. Next local step: read-only worker queue inspection; no --apply or --watch until reviewed. Do not rebuild or recreate successful Sites. The 30-task checklist states remain 1 source-verified, 1 implemented awaiting corrected revision CI/runtime, 12 partial and 16 pending because the broader acceptance gates remain open.

## Worker queue decoding fix — 2026-12-04
User report at e728812: context.py --check passed (110 source files, 11 routes, 28 pack entries); read-only worker stopped with JSONDecodeError. No --apply/--watch used; no provision attempt. Actual failing stage was not logged, and queue emptiness is not yet verified. Pinned [Frappe v16.61.0 execute implementation](https://github.com/frappe/frappe/blob/v16.61.0/frappe/commands/utils.py) prints results only when truthy, so an empty list yields no JSON. Replaced only worker queue read with a fixed env/bin/python query in existing platform backend; explicitly initializes platform-dev.localhost, calls existing require_local, requires exact installed apps, reads bounded queued jobs, rolls back, emits {"jobs":[]} even for empty queue, destroys connection. Strict decoder rejects blank/malformed or invalid payloads and duplicate IDs, never assumes blank means empty. Safe stage labels distinguish preflight/queue failures; four regression tests added. No image rebuild or platform migration required. Retry read-only worker from updated worktree. Prior local 68 tests remain historical; new CI and local retry pending. No main changes.

## Worker read-only acceptance — 2026-12-04
User local rerun at 0e4092a passed context.py --check (110 source files, 11 routes, 28 pack entries) and returned [] from the corrected worker. This verifies preflight, local platform query and explicit empty-queue handling. No queued jobs at probe time; no --apply/--watch or provisioning, no database mutation. Earlier JSONDecodeError no longer reproduced. New worker regression suite not yet reported as run; prior 68 tests remain historical. Next: targeted worker regression tests, then a dedicated synthetic queued request, inspect and approve one-shot --apply only with the intended sole job in queue. Do not start --watch yet. Preserve previous Sites and volumes. No main changes or platform migration.

## Worker regression and nonempty queue acceptance — 2026-12-04
User report at 765f46c: context.py --check passed (110 files, 11 routes, 28 pack entries), all nine targeted worker tests passed including four regressions added by the queue fix. Existing local platform accepted synthetic request worker-test-01.localhost / job 640rgref4d. Subsequent read-only worker query returned exactly that single Queued job at attempt 0. No --apply yet; no third Site creation proof. Next step: one-shot --apply after reconfirming the same sole queued job and ensuring no concurrent operator or worker, followed by queue inspection and job status check. Existing worker selects the first queued job (not a job-specific apply argument); do not change queue concurrently or start --watch. Never share private worker credentials, and do not retry an ambiguous attempt or create a duplicate request. Prior CI applies to earlier source; latest local targeted tests passed. No source changes, deployment or main merge.

## A3 V3 cinematic hero (separate branch, 2026-12-04)
See [V3 cinematic design and acceptance](frontend/v3-cinematic.md). Original scroll-driven storefront exploded view, using existing Motion + CSS perspective with no new dependencies. Preserves A1/A3 routes and backend; static fallback for mobile/reduced motion/pause. Source implemented, new CI and local browser/visual review pending. This is a separate creative branch; six-phase integration and main are unchanged.

## Authorized consolidation — 2026-12-04
User explicitly requested merging all branches into main. Consolidation candidate uses V3 e9ba1972f536bb86c06321e50e5e7517b788647c, which already contains the full ancestry of all nine development/docs branches and previous main 23691fe. The historical connector write-test branch 9d865da has zero net changed files (temporary file created, modified and removed); its ancestry is included without adding test artifacts. Existing source tree retained, only documentation updated. This consolidation is not a production release: V3 browser/CI acceptance, worker live creation for queued job 640rgref4d, authenticated isolation, and all outstanding six-phase gates remain open. No manual deployment, migrations, volume changes or branch deletion authorized. Git-connected deployment settings could not be verified (Vercel team access denied). Local full checkout/context.py execution blocked by DNS in the assistant environment; verify actual source fingerprint set against Git tree and run context.py locally/CI. Prior tests are historical evidence, not proof of this revision. The authoritative branch is main once the consolidation commit is merged.

## Local acceptance after consolidation — 2026-12-04
User report: Worker at 59a2870 passed expected-job guard, provisioned and verified worker-test-01.localhost (job 640rgref4d), printed Worker verified and returned [] on subsequent read-only queue query. Worker code requires Succeeded and attempt increment before success message; one-shot scope verified. Do not repeat this request, enable watch, or infer crash recovery/concurrency acceptance. Third Site grant isolation has not been independently probed; prior two-Site SELECT and zero-row write evidence remains valid. V3 at e9ba197 passed context.py --check (115 files, 11 routes, 29 pack entries), npm ci (48 installed, 49 audited, zero reported vulnerabilities), six unit tests, Next dev ready 336ms and GET / HTTP 200 in 382ms. User stopped server with Ctrl+C. Browser E2E, production build and visual/frame-rate review remain pending. Remote main ee04459 already contains all prior branches. Local main e1027dc fast-forward aborted because modified .gitignore and untracked AGENTS.md would be overwritten. Preserve both in a scoped stash or external backup, then fast-forward without overwriting ignored files; review rather than blindly pop stash. No local main update or full merged revision context check reported yet. No deployment, migration or volume change requested. This evidence-only update is prepared on a topic branch for review; existing main is not changed by it.

## Consolidated main local verification — 2026-12-04
User report: scoped stash preserved local .gitignore and AGENTS.md. Local main fast-forwarded from e1027dc to ee04459; HEAD, origin/main and origin/HEAD match. context.py --check passed: 115 source files, 11 routes, 29 pack entries. Git reported no tracked changes afterward, but .env.local, .github/workflows/openwiki-update.yml, infrastructure/.gitignore and openwiki/ remain untracked. Preserve and review these locally; never stage secrets or blindly pop the stash. This confirms source/document consistency for merged main, not a fresh full runtime suite. No code change or production deployment. Record in existing evidence PR #11; main unchanged by this documentation update.

## Consolidated main acceptance suite — 2026-12-04
User-reported run from the synchronized main worktree: 62 infrastructure tests, 4 policy tests, 6 frontend unit tests and 16 Chromium browser tests passed (88 total, 0 failures, 2 intentional desktop/mobile applicability skips). context.py --check verified 115 source files, 11 routes, 29 pack entries; Compose model and nginx syntax passed. npm ci installed 48 packages and audit reported 0 vulnerabilities. Next.js 16.5.0 production static export compiled and generated 19/19 pages. Playwright Chromium desktop/mobile assertions include RTL/navigation, catalog/preview, local finder, internal routes, theme selection/gallery/pause, reduced motion, V3 forward/reverse sticky scroll and static mobile fallback. Browser suite completed in 6.2s. The printed FAIL inside the redaction test is intentional, and external home-directory lockfile/Pop!_OS browser fallback warnings did not prevent success. No fresh native Frappe, live tenant provisioning or authenticated tenant isolation suite was executed in this invocation. Static export is not canonical backend image or production deployment verification; real-device visual/performance review remains open. Prior local log confirmed ee04459; this run did not independently print HEAD. Existing evidence PR #11 updated only; no source, main, deployment, migration or volume changes.

## Mega reference theme first increment — 2026-12-04
Source 5881638133ed729502eea33516b0ffe6b60ebad2 adds a Persian RTL retail reference theme, 22 typed settings, 13 logical views, eight read and eight action identifiers, fixture-only catalog/cart, visual controls and in-memory draft/published snapshots. See [Mega theme](mega-theme.md). No native Builder export/import, tenant persistence, real commerce adapter, merchant authorization or actual checkout. No dependency, Docker, existing Site or main changes. New tests authored; CI/local execution pending.
