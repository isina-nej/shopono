# Source status and open gates

Reviewed source: `224b516146e41843f8ab2f9491e1dc95670f11da`. Phase-zero code implemented, runtime not verified. No full Shopono Docker run, DB isolation, checkout or production audit recorded. Original main remains unchanged.

| ID | Status | Evidence / remaining work |
|---|---|---|
| INF-01 | code fixed | bench set-config; live configurator gate R2 |
| INF-02 | code fixed | host wrappers and explicit operator env; live R3 |
| INF-03 | implemented, unverified | custom build, canonical manifest and app installation; R1/R3 |
| INF-04 | code fixed | official start.sh Gunicorn; R4 |
| INF-05 | mock verified | same-image nginx/assets; live R4 |
| INF-06 | code fixed | health dependencies and restart; worker/job test R4 |
| SEC-01 | mock verified | trusted local Host routing, ready marker, forged header overwrite; live R6 |
| SEC-02 | partial | root restricted, random env, distinct password from root; production secret store/rotation open |
| SEC-03 | partial | loopback only, private route guards; TLS/rate limits/authenticated isolation open |
| OPS-01 | partial | backup wrapper/runbook; off-host schedule, restore/monitoring/migration automation open |
| SAAS-01 | not implemented | commerce_platform placeholder |
| IR-01 | not implemented | commerce_iran placeholder |
| QA-01 | partial | 12 offline/mock tests passed, check.sh; CI workflow configured; execution evidence and full integration open |
| LEG-01 | not implemented | project license selection |

11 Compose definitions (9 long-running and two one-shot/profiled). Default isolated project shopono-phase-zero on port 8090. Single canonical apps manifest and checked lock; no duplicate legacy Dockerfile. No custom API or SaaS control plane. See [testing](testing.md).

## Unknowns
Local Docker/old data state, candidate image build compatibility, actual provisioned Sites, database isolation, performance, authenticated file/record access, production deployment. Do not infer completion from source.

## Phase-one work initiated
Frappe Shop lab code added; prepare/build/start/smoke commands available. Lab has dedicated Compose project shopono-shop-lab, image and volumes, port 8091, single allowed Site. No Shop image built or real Site/merchant tested yet. Shared Webshop configuration unchanged. Explicit merchant/theme/platform requirements recorded. Engine selection and super-admin implementation remain open. See [evaluation](shop-engine-evaluation.md).

## Control-plane MVP
SAAS-01 now partially implemented: commerce_platform native app, three DocTypes, native Desk Page, roles, request/retry and local claim/finish/fail. Dedicated platform dev launcher plus operator bridge for running phase-zero Webshop merchant stack. No real platform install or bridge run yet. Shop lab S1 passed and basic routes/theme switch verified by user; initial intermittent timeouts and authenticated tests unresolved. Prior phase-zero Webshop runtime gates are not established by Shop lab evidence. See [control-plane](control-plane.md).

## A1 stabilization — baseline runtime evidence and current branch
User-reported local log (2026-12-04): checkout of 23678f5, check.sh ran 24 infrastructure tests and 4 policy tests, all OK; 56 source fingerprints, Compose and nginx passed. Platform derivative image built in 5.1s, reported manifest list SHA256 d8e50f150e4f4b7635c91022e4a767a42674aa8af1e0818ce6fb8cea53d1c481. Fresh independent volumes/network, Frappe and commerce_platform install, configurator exit 0, 9 running services and migration completed. Scheduler reported disabled during Site creation; do not claim scheduler execution. User confirms login. This is bootstrap/login evidence, not proof of actual job execution or role restrictions. Prior Shop image and switch evidence remains recorded in shop-engine-evaluation.md; timeout cause remains unresolved.
A1 adds strict installed-app allowlist, validates merchant provisioner before claiming and redacts captured command output, explicit existing platform workspace selection, native role tests, safe B1 report and bidirectional real database read denial check. New changes not yet verified in user runtime. See [A1/B1](a1-b1.md). Automated worker, reconciliation and final Shop security decision remain open.

## B1 first report
User 49eef30: offline/model/platform installed apps passed; three HTTP checks hit AttributeError (confirmed HTTP function shadowed module in source); native scratch failed with unspecified CalledProcessError; pair provisioning blocked. Corrected HTTP helper with real loopback regression test, stage-level native diagnostics and fresh retry. Native failure root cause not yet determined; no claim that it is fixed. No main changes or merchant creation.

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
