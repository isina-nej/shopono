# Six-phase execution — coordinated workstreams (2026-12-04)

This is the first implementation increment, not a declaration that all six phases are complete. One coding session performs separate architecture, core, commerce/theme, merchant, commercial frontend, localization and QA workstreams; no independent autonomous agents were launched. Use [six-phase-gates.json](six-phase-gates.json) as the exact 30-task checklist. Existing A1 runtime evidence remains valid for the prior commit only.

## Integration and safety
- Base A1 ee6f475, merge parent A3 V2 220b140. Curated integration retains A1 operational evidence and adds frontend sources, lockfile, tests and frontend docs. Main and existing branches are not modified.
- New branch development/six-phase-integration. No deployment, no secret injection, no public API expansion for provisioning, no Docker socket in web containers.
- Workstreams use the native Frappe APIs and DocTypes, avoid recreating ERPNext commerce, and use only free/open-source implementation dependencies. No commercial price, payment credentials, or real account data assumed.

## First implementation increment
1. Core: explicit host worker polls queued jobs through fixed local Administrator CLI, preflight checks actual Compose workdirs and scripts-disabled sites; single local lock, private credential and started/done journal outside checkout, read retries and bounded provisioner CLI timeout. Timeout leaves Running for human reconciliation: Docker may still be executing. Interrupted/failed journals block the worker, no automatic adoption or deletion. A new job creates Administrator credential only; owner invitation still pending. Never send credential files or raw logs.
2. Theme: native Shopono Theme Package draft metadata (engine/version/checksum), owner-only creation, no uploaded code or activation. No final engine selection, draft rendering, switch retention or publish/rollback proof.
3. Merchant: owner-only identity reservation on verified provisioned Site, locked and audited, repeat same identity idempotent, transfer refused. Does not grant login or roles. New synthetic storefront/DB-write/session acceptance script. The session test requires two distinct existing non-admin test users, not Administrator.
4. Commercial: native Shopono Plan draft registry, explicit integer IRR price and limits, no active offers or payment/subscription entitlement. A3 V2 integrated without fake backend connection. No real signup, checkout, payment or billing.
5. Iran: pure exact IRR/toman functions and Persian/Arabic digits, no float rounding; package not installed into merchant Sites.
6. Release: preserve separate CI gates, integrate source inventory and update documentation; no release or production approval.

## Local acceptance sequence
Do not use the running A1 merchant or platform stack for schema mutation before fresh isolated integration tests pass. From repository root:
```bash
git fetch origin
git worktree add ../shopono-six-phase origin/development/six-phase-integration
cd ../shopono-six-phase
bash infrastructure/scripts/check.sh
python3 infrastructure/scripts/a1-acceptance.py --native-tests --native-retry
```
Existing test runner uses sibling platform/shop lab workspaces; creates new scratch DB and local image only. New native tests include draft plans, themes and identity assignment. CI is not evidence of this runtime.
For read-only and zero-row SQL probes against the existing A1 synthetic stores:
```bash
python3 infrastructure/scripts/tenant-security.py --merchant-dir ../shopono-a1/infrastructure --sites a1-dbdaa50fa0-a.localhost a1-198a66018f-b.localhost
```
Use --sessions only after separate synthetic non-admin merchant accounts are prepared. Zero-row SQL denies cross-DB writes but does not prove all grants, cache or file authorization. Do not copy secret files.
Worker read-only queue inspection (no Site creation):
```bash
python3 infrastructure/scripts/provision-worker.py --platform-dir ../shopono-platform-dev/infrastructure/.platform-dev --merchant-dir ../shopono-a1/infrastructure
```
Apply/watch are deliberately NOT in the acceptance sequence. Review queued jobs, approve a dedicated synthetic request and credential directory, then run explicit --apply with the same paths; --watch only after one-shot success. No auto-retry of mutating/ambiguous attempts; unfinished journals require reconciliation before restart. Credentials are plain local files with mode 0600, not a production secret manager. The provisioning CLI timeout is not a guarantee of container termination.
Do not migrate the existing platform, enable live payment, or publish externally until approved. Local A3 V2 frontend from frontend/ uses npm ci, npm test, npm run dev; choose a different port or stop the old frontend first. Existing A1 two-tenant proof does not cover this branch's new features.

## TODO refresh — 2026-12-04
Integration commit 3b965d2: backend CI 47235758553 and A3 frontend CI 47235758545 both completed successfully. Backend validator step includes document/tools/context.py --check; frontend workflow succeeded. This does not establish new local runtime behavior. The [TODO](TODO.md) and [machine-readable checklist](six-phase-gates.json) now record 1 source-scoped verified integration, 1 CI-passed implementation awaiting runtime, 12 partial and 16 pending tasks, with next actions. Main remains unchanged; no deployment or migration authorized.

## Local six-phase acceptance evidence — 2026-12-04
User report at 3b965d2: 58 infrastructure tests + 4 policy tests all OK; context.py --check verified 110 source files, 11 routes, 27 pack entries; native Compose and nginx passed. Seven A1 checks passed, including six native Frappe lifecycle/role/plan/theme/owner tests on fresh isolated scratch project shopono-a1-test-0b02f039; scratch stopped and volumes preserved. Separate tenant-security run: exact app inventory, ping, home and Webshop catalog passed on both existing synthetic merchant Sites; actual database accounts own SELECT and cross SELECT denied; cross INSERT/UPDATE/DELETE zero-row statements denied in both directions. Authenticated session isolation SKIP because distinct non-admin test users not prepared. Full file/cache/session isolation, all SQL privileges, live worker provisioning and existing platform migration remain unverified. Next local step: read-only worker queue inspection; no --apply or --watch until reviewed. Do not rebuild or recreate successful Sites. The 30-task checklist states remain 1 source-verified, 1 CI-passed, 12 partial and 16 pending because the broader acceptance gates remain open.

## Worker queue decoding fix — 2026-12-04
User report at e728812: context.py --check passed (110 source files, 11 routes, 28 pack entries); read-only worker stopped with JSONDecodeError. No --apply/--watch used; no provision attempt. Actual failing stage was not logged, and queue emptiness is not yet verified. Pinned [Frappe v16.61.0 execute implementation](https://github.com/frappe/frappe/blob/v16.61.0/frappe/commands/utils.py) prints results only when truthy, so an empty list yields no JSON. Replaced only worker queue read with a fixed env/bin/python query in existing platform backend; explicitly initializes platform-dev.localhost, calls existing require_local, requires exact installed apps, reads bounded queued jobs, rolls back, emits {"jobs":[]} even for empty queue, destroys connection. Strict decoder rejects blank/malformed or invalid payloads and duplicate IDs, never assumes blank means empty. Safe stage labels distinguish preflight/queue failures; four regression tests added. No image rebuild or platform migration required. Retry read-only worker from updated worktree. Prior local 68 tests remain historical; new CI and local retry pending. No main changes.

## Worker read-only acceptance — 2026-12-04
User local rerun at 0e4092a passed context.py --check (110 source files, 11 routes, 28 pack entries) and returned [] from the corrected worker. This verifies preflight, local platform query and explicit empty-queue handling. No queued jobs at probe time; no --apply/--watch or provisioning, no database mutation. Earlier JSONDecodeError no longer reproduced. New worker regression suite not yet reported as run; prior 68 tests remain historical. Next: targeted worker regression tests, then a dedicated synthetic queued request, inspect and approve one-shot --apply only with the intended sole job in queue. Do not start --watch yet. Preserve previous Sites and volumes. No main changes or platform migration.

## Worker regression and nonempty queue acceptance — 2026-12-04
User report at 765f46c: context.py --check passed (110 files, 11 routes, 28 pack entries), all nine targeted worker tests passed including four regressions added by the queue fix. Existing local platform accepted synthetic request worker-test-01.localhost / job 640rgref4d. Subsequent read-only worker query returned exactly that single Queued job at attempt 0. No --apply yet; no third Site creation proof. Next step: one-shot --apply after reconfirming the same sole queued job and ensuring no concurrent operator or worker, followed by queue inspection and job status check. Existing worker selects the first queued job (not a job-specific apply argument); do not change queue concurrently or start --watch. Never share private worker credentials, and do not retry an ambiguous attempt or create a duplicate request. Prior CI applies to earlier source; latest local targeted tests passed. No source changes, deployment or main merge.

## Local acceptance after consolidation — 2026-12-04
User report: Worker at 59a2870 passed expected-job guard, provisioned and verified worker-test-01.localhost (job 640rgref4d), printed Worker verified and returned [] on subsequent read-only queue query. Worker code requires Succeeded and attempt increment before success message; one-shot scope verified. Do not repeat this request, enable watch, or infer crash recovery/concurrency acceptance. Third Site grant isolation has not been independently probed; prior two-Site SELECT and zero-row write evidence remains valid. V3 at e9ba197 passed context.py --check (115 files, 11 routes, 29 pack entries), npm ci (48 installed, 49 audited, zero reported vulnerabilities), six unit tests, Next dev ready 336ms and GET / HTTP 200 in 382ms. User stopped server with Ctrl+C. Browser E2E, production build and visual/frame-rate review remain pending. Remote main ee04459 already contains all prior branches. Local main e1027dc fast-forward aborted because modified .gitignore and untracked AGENTS.md would be overwritten. Preserve both in a scoped stash or external backup, then fast-forward without overwriting ignored files; review rather than blindly pop stash. No local main update or full merged revision context check reported yet. No deployment, migration or volume change requested. This evidence-only update is prepared on a topic branch for review; existing main is not changed by it.
