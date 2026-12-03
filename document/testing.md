# Verification and acceptance

Reviewed source `224b516146e41843f8ab2f9491e1dc95670f11da`. Separate static/mock evidence from runtime.

## Run offline suite
From repository root:
```bash
python3 -m unittest discover -s infrastructure/tests -v
bash infrastructure/scripts/check.sh
python3 document/tools/context.py --check
```
check.sh runs unit tests and docs checker; validates native Compose model when available and nginx syntax when available. REQUIRE_TOOLS=1 makes missing native validators an error. It uses synthetic config, no DB/images started.

## Recorded evidence (2026-12-01)
- Python 3.13 isolated fixture; 12 unittest cases passed (11 provision/build/syntax/guard checks and one nginx integration test with multiple assertions). Test copies matched GitHub blob hashes; final provisioning, nginx, shell and manifest inputs checked.
- Nginx 1.26.3 native syntax check passed. Real nginx + synthetic files and mock backend tested local Site routing, unknown/incomplete Host, forged headers, protected path, attachment and assets. Only fixture paths/ports/upstreams substituted.
- init-env generated 64 hex characters and file mode 0600; repeated init refused overwrite; default project/port isolation checked.
- Shell wrappers rejected invalid hostname. Initial synthetic nginx harness failed because root-launched worker could not traverse mode-0700 fixture; fixed fixture permissions, no production data involved; final test passed.
- Full Git clone unavailable (DNS); Docker Engine/Compose absent in test environment. Native docker compose config, image build, app installation and live Site smoke tests NOT run. This file is not proof of CI execution.

## Runtime gates
| Gate | Expected evidence |
|---|---|
| R1 | Custom image builds; exact app versions and digest recorded |
| R2 | Configurator exits 0; required shared config keys and assets present |
| R3 | Platform and two tenant Sites created; distinct DBs and credentials |
| R4 | HTTP ping, static assets, WebSocket and worker job succeed |
| R5 | Product -> cart -> test checkout -> order |
| R6 | Negative isolation for data, sessions, files and spoofed host |
| R7 | Independent backup and restore, migration rehearsal |
| R8 | Provisioning retry, duplicate request and recovery |

All R1–R8 remain open. After clean bootstrap run `python3 infrastructure/scripts/smoke-test.py platform.localhost fashion.localhost mobile.localhost`; this only tests read-only ping/protected/unknown-host. Authenticated tests need synthetic tenant data. Record commands, versions, outcome and sanitized evidence.

CI workflow .github/workflows/phase-zero.yml runs check.sh with REQUIRE_TOOLS=1 on development branch pushes and pull requests. CI does not build the image or start real Sites. Check actual run outcome rather than assuming success.

## Phase-one lab tests
Offline test_shop_lab.py verifies isolated generated config, app order, secret mode, no base configuration mutation, overwrite refusal, env override sanitization and fail-closed source adaptation. CI outcome must be checked. Runtime gates and theme/authorization checks are defined in [evaluation](shop-engine-evaluation.md); none are claimed passed at authoring time.

The lab native Compose test (when Docker Compose CLI is available) validates the generated model without starting containers and asserts a foreign volume is rejected.

## Control-plane checks
Offline tests: infrastructure/apps/commerce_platform/tests/test_policy.py, infrastructure/tests/test_platform_dev.py, existing phase-zero provisioning no-adoption case. check.sh now discovers both suites. Native Frappe integration test in commerce_platform/platform_control/doctype/shopono_tenant/test_shopono_tenant.py verifies duplicate reservation, job transitions, stale attempt, invalid evidence, audit and Guest denial. It is not executed by offline CI. Run only on a disposable platform test Site with testing enabled, after successful install. Example inside platform workspace: docker compose exec -T backend bench --site platform-dev.localhost set-config allow_tests true; then bench --site platform-dev.localhost run-tests --app commerce_platform; disable allow_tests afterwards. Never run on production. Additional acceptance: authenticated Owner vs Operator/merchant access, no direct writes, two real distinct merchant DB users, explicit job bridge, failure/recovery, actual UI and route. User-reported Shop evidence in [engine evaluation](shop-engine-evaluation.md).

## A1 stabilization tests and local acceptance
The user ran 28 prior offline tests (24+4) with OK, native Compose and nginx validation on baseline 23678f5. This branch adds six acceptance-script tests (redaction, negative HTTP status, DB evidence, probe compilation, scratch refusal, workspace mismatch), extends native Frappe integration tests to Owner/Operator/outsider, direct-write and local-method permissions. The live acceptance report distinguishes PASS/FAIL/BLOCKED/SKIP. Default is read-only against current Shop and platform. --native-tests creates a fresh isolated database and lightweight image; no running platform upgrade. --provision-pair is explicit synthetic provisioning on a verified running Webshop baseline. --sites checks two existing sites with real pymysql connections using local per-Site credentials and bidirectional SELECT denial. No authentication/file/cache isolation claims from this DB-only probe. See [A1/B1 runbook](a1-b1.md).

## Regression and diagnostic additions
The real loopback HTTPServer test invokes ping without mocking the transport, catching module/function shadowing. Native stage test ensures secret-bearing subprocess output is not printed. --native-retry creates a fresh project and scratch DB without deleting the prior failed artifacts; stage errors identify the failed command category. Local re-test pending.

## B1 second report (2026-12-04)
User run at 1c0aab2: all six offline/model/app/HTTP/Guest/Shop checks passed. Fresh scratch shopono-a1-test-0ee2eae3 built and provisioned successfully, but failed at enable tests with ValueError; scratch stopped and volumes retained. Frappe v16.61.0 frappe/commands/utils.py uses ast.literal_eval for set-config -p, so lowercase true was invalid. Corrected to repr(True) and added regression test for the actual CLI argument. Native test execution and merchant isolation remain unverified. Retry via --native-tests --native-retry; no main changes or deletion of previous scratch data.

## B1 native acceptance evidence (2026-12-04)
User-reported third B1 run on 2026-12-04 at 61c8a72: all seven executed checks PASS (offline, platform model, installed apps/scripts, HTTP ping, anonymous denial, five Shop apps/six routes, three native Frappe tests on fresh isolated scratch DB). Scratch project shopono-a1-test-d226ab7c stopped with volumes preserved. Merchant negative database isolation SKIP; two real merchant jobs and cross-database read denial remain pending. Initial host bench command was unavailable as expected; Bench runs inside Docker. CI run 47217799531 completed successfully. These native tests exercise transactional lifecycle and role boundaries on the scratch DB, not actual external provisioning or all authenticated HTTP/file/session isolation. Next gate: verify phase-zero Webshop stack on 8090 in its actual workdir; do not adopt old volumes or use Shop lab as merchant baseline.

## Merchant build interruption (2026-12-04)
User-reported merchant build on ab1b23a failed in pinned upstream base stage, after apt and Node installation, with curl exit 56 (TLS unexpected EOF), consistent with interrupted wkhtmltopdf release download. .env was created; subsequent stack startup was not executed due to set -e. Pair acceptance passed six live/offline checks but failed before a synthetic request was reported; merchant provisioning/isolation not established. Prior three native tests remain passed. Build wrapper now applies an exact-match local patch to the pinned upstream Containerfile for wkhtmltopdf download retries (4 retries, connect/max timeouts, TLS verification unchanged). Default clean build remains; --reuse-cache explicitly allows local BuildKit reuse for development retry. Upstream commit and app locks unchanged; before/after ref checks retained. No image build verified remotely.

## Merchant Python dependency download interruption (2026-12-04)
User build at dfb7a37: base 5/5 completed in 221.1s, builder system packages completed in 88.0s; bench init cloned locked Frappe commit and resolved 210 packages, then uv timed out connecting to https://pypi.org/simple/hatchling/ after 3 retries; frappe-flow build dependency resolution failed (exit 167). Prior wkhtmltopdf interruption was overcome. No merchant image or merchant sites established. CI at dfb7a37 succeeded. New exact-match builder-step patch exports UV_HTTP_CONNECT_TIMEOUT=45, UV_HTTP_TIMEOUT=120, UV_HTTP_RETRIES=8, UV_CONCURRENT_DOWNLOADS=4, UV_CONCURRENT_BUILDS=2. With --reuse-cache, a uid=1000 private BuildKit cache mount preserves uv packages across retries; UV_LINK_MODE=copy prevents dependency on mounted cache at runtime. Base recipe unchanged from prior revision; completed layers may be reused. No changes to TLS verification, package index, app locks or main. See https://docs.astral.sh/uv/reference/environment/ and https://docs.astral.sh/uv/guides/integration/docker/. Native merchant build still pending; CI is offline only.

## Local merchant derivative fallback (2026-12-04)
User local diagnostics: Docker Hub registry and auth return HTTP 403 both from host curl and BuildKit; ECR Public TLS handshake timeout twice. PyPI hatchling and GitHub host HTTP 200; no daemon/shell HTTP proxy configured. Python base tag absent from local images; Docker default driver, 98 GiB free and ~50 GB build cache reported. User verified local shopono/shop-lab:fb328208 contains Python 3.14.10, uv 0.13.10, Bench 5.31.1, Frappe/ERPNext 16.61.0, Payments 16.0.2, Builder 1.40.1, Shop 0.0.1, baked assets and node_modules. Login bash reported node missing; pinned upstream recipe sets NVM current/bin in PATH, so derivative uses explicit PATH and verifies node/yarn. Pinned Webshop source has no project runtime Python dependency additions, uses flit_core build backend, two bundles. New explicit --from-shop-lab development fallback verifies recorded base image digest and exact compatible source locks; fetches only pinned Webshop source; creates a new local derivative without an external syntax image, using existing local base and --pull=false. Removes Shop only in derivative, preserves base original and other apps, installs Webshop without re-resolving runtime deps, builds Webshop assets via Frappe's underlying production esbuild task (not full bench rebuild), verifies existing non-Shop manifest entries remain and new JS/LTR/RTL CSS exist, validates import/app inventory in a network-disabled container before tagging. This is not a canonical reproducible build; inherited transitive dependencies and translations have not been independently validated, and local build/runtime tests are pending. No changes to main, existing volumes or A3. Original clean build remains default. Build may still require GitHub and PyPI for flit build requirements; do not disable TLS. Webshop is only a conservative merchant baseline for isolation testing, not final Shop engine selection.

## Merchant derivative bootstrap evidence (2026-12-04)
User-reported 2026-12-04 local run at 61d9b11: --from-shop-lab fetched Webshop 5d14c61f4a771587ebdc0b6a1fec2c8921cf60bf, built derivative in 7.9s and passed Webshop asset/app inventory validation in the post-build network-disabled container. Merchant image shopono/commerce:16.61.0-1 manifest list sha256:acded69da0b70bbcb4c214adc8cb52ab3abd207a76e6d6a4d11995233f3515a8. Fresh shopono-phase-zero network and four named volumes created. Compose up succeeded: configurator exited 0, nine permanent services running; MariaDB, Redis cache/queue, backend, frontend and websocket report healthy, workers/scheduler running. Frontend bound 127.0.0.1:8090. CI 47227503325 passed. This proves local derivative build and stack bootstrap, not canonical clean image build, Site install, actual scheduler execution or tenant database isolation. No merchant Site or job creation yet established. Next run --provision-pair from the A1 checkout against this exact infrastructure workdir, with two separate private strong Administrator passwords. No full image rebuild or native-test retry required. Do not retry blindly after partial provisioning failure.

## First merchant provisioning and pair resume (2026-12-04)
User-reported pair run at 2505a03: six prerequisite checks passed; synthetic A a1-dbdaa50fa0-a.localhost, job ngu3hgi370, was provisioned and verified. B password prompt then ValueError before B request was reported; consistent with password validation failure (exact reason unknown; do not request password). No cross-DB isolation result. Added explicit --resume-job with --provision-pair, verifies specified successful synthetic A job, exact app inventory and ping before creating only a new B. No adoption, reinstallation or password reset of A. Invalid password prompts repeat with fixed safe guidance; fresh runs collect both distinct passwords before creating either Site. On resume user must choose B password distinct from existing A; existing secret is not requested or checked. If B request/provisioning has already been attempted in a later run, inspect and reconcile before creating another B. Prior native tests remain passed.
