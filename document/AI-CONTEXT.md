# Shopono — compact AI context

Reviewed source: `224b516146e41843f8ab2f9491e1dc95670f11da` (2026-12-01). Read [status](status.md) and task route in [project-map.json](project-map.json).

## Mission and invariants
Self-hosted Shopify-like SaaS store builder, not a marketplace. Shared code/image per Bench, database and files per Frappe Site, separate central platform Site. Iran commerce support is planned. No mandatory paid tooling. Never assume untested runtime or cross-tenant security.

## Current implementation
Phase-zero local infrastructure on development/phase-zero. Compose has 11 definitions: MariaDB, two Redis, configurator (one-shot), Gunicorn backend, same-image nginx frontend, WebSocket, scheduler, short and long workers, and an operator-only provisioner (ops profile). Default new Compose project shopono-phase-zero, host loopback port 8090; no published DB/Redis/backend/websocket ports. Old volumes must not be reused automatically.

Custom image via pinned official frappe_docker builder; Frappe and ERPNext v16.61.0, Payments v16.0.2, Webshop version-16 checked commit, Builder v1.40.1. Build remains unverified. Single apps.json and dependencies.lock.json; build checks moving refs before and after. MariaDB 11.8 and Redis 7 series tags are mutable.

Provisioner validates *.localhost hostnames/passwords, serializes jobs with flock, installs ERPNext/Payments/Webshop/Builder, verifies installed apps, then creates .shopono-ready. Existing unmarked Sites refused, no force/drop/reinstall. Nginx rejects unknown/incomplete Sites, overwrites Site header and restricts protected routes. DB root credential is absent from web/backend/worker environments; local Docker operators remain trusted. No public deployment/TLS/custom domains yet.

## Source entrypoints
- infrastructure/compose.yaml, .env.example, nginx.conf, README.md
- infrastructure/apps.json, dependencies.lock.json, scripts/build-image.py
- scripts/init-env.sh, configure.sh, create-site.sh, create-tenant.sh, provision.py (under infrastructure/)
- scripts/check.sh, smoke-test.py, backup-site.sh and tests/

## Evidence and gaps
12 offline/mock tests passed in local isolated fixture; exact source hashes checked. Real nginx syntax and synthetic edge routing tested. Full image build, Compose native validation, Site creation, database isolation, checkout, WebSocket and backups/restore not verified. No custom Python Frappe apps, API or control plane; commerce_platform and commerce_iran are README placeholders. See [testing](testing.md) and [roadmap](roadmap.md).

Follow root AGENTS.md. Do not merge/deploy or use destructive operations without approval. Use `bash infrastructure/scripts/check.sh` and update docs/fingerprints on changes.

## Product direction and new evaluation
Merchant storefront/dashboard, selectable and customizable themes, preserved edits on switching, independent databases and central super-admin are explicit product requirements. An isolated Frappe Shop experiment is implemented in infrastructure/scripts/shop-lab.py (separate project, port 8091, one Site; no shared Bench safe_exec change). Main engine remains Webshop until acceptance. See [evaluation](shop-engine-evaluation.md), [theme contract](theme-engine.md), [control plane](control-plane.md). Runtime not verified. Reviewed source 9e9c5ee7d7d2913f21f86c405e2cc807ae1c5519.

## Native control-plane MVP
Source review 90bdab0563d7c216e5ddb0a6bd0d43e385b7c3a7: commerce_platform v0.1.0 now exists as a real installable Frappe app; three standard DocTypes, two roles and native Desk Page shopono-platform. Separate platform-dev.localhost Site/project/DB at 8092, server scripts disabled, only Frappe + commerce_platform installed. Web API queues store requests and owner retries; local Administrator CLI claims and records results; host bridge targets separate running phase-zero Webshop stack at 8090, never the Shop lab. No Docker socket in web app. State Provisioned means local checks only, not public production activation. Initial platform app not yet installed/runtime tested. User-reported Shop lab build, app install, route and theme switch passed; intermittent initial timeouts, preservation/checkout/security still open. See [control-plane](control-plane.md) and [Shop evidence](shop-engine-evaluation.md).

## A1 stabilization
User confirms platform bootstrap/login; local log records 28 tests, image build, installation and migration, not job/role verification. A1 script provides read-only health/guest checks, isolated native Frappe tests and explicit two-store Webshop provisioning with real negative DB read tests. Read [A1/B1](a1-b1.md) before further work. Do not treat skipped tests as passed. Existing Shop lab and platform environments remain unchanged; no main merge.

B1 first runtime report: three initial checks passed, HTTP probe failed due to source name collision (corrected), native test subprocess failure still unresolved, provisioning pair blocked. Use corrected script --native-tests --native-retry. See A1/B1 runbook.

## B1 second report (2026-12-04)
User run at 1c0aab2: all six offline/model/app/HTTP/Guest/Shop checks passed. Fresh scratch shopono-a1-test-0ee2eae3 built and provisioned successfully, but failed at enable tests with ValueError; scratch stopped and volumes retained. Frappe v16.61.0 frappe/commands/utils.py uses ast.literal_eval for set-config -p, so lowercase true was invalid. Corrected to repr(True) and added regression test for the actual CLI argument. Native test execution and merchant isolation remain unverified. Retry via --native-tests --native-retry; no main changes or deletion of previous scratch data.

## B1 native acceptance evidence (2026-12-04)
User-reported third B1 run on 2026-12-04 at 61c8a72: all seven executed checks PASS (offline, platform model, installed apps/scripts, HTTP ping, anonymous denial, five Shop apps/six routes, three native Frappe tests on fresh isolated scratch DB). Scratch project shopono-a1-test-d226ab7c stopped with volumes preserved. Merchant negative database isolation SKIP; two real merchant jobs and cross-database read denial remain pending. Initial host bench command was unavailable as expected; Bench runs inside Docker. CI run 47217799531 completed successfully. These native tests exercise transactional lifecycle and role boundaries on the scratch DB, not actual external provisioning or all authenticated HTTP/file/session isolation. Next gate: verify phase-zero Webshop stack on 8090 in its actual workdir; do not adopt old volumes or use Shop lab as merchant baseline.

## Merchant build interruption (2026-12-04)
User-reported merchant build on ab1b23a failed in pinned upstream base stage, after apt and Node installation, with curl exit 56 (TLS unexpected EOF), consistent with interrupted wkhtmltopdf release download. .env was created; subsequent stack startup was not executed due to set -e. Pair acceptance passed six live/offline checks but failed before a synthetic request was reported; merchant provisioning/isolation not established. Prior three native tests remain passed. Build wrapper now applies an exact-match local patch to the pinned upstream Containerfile for wkhtmltopdf download retries (4 retries, connect/max timeouts, TLS verification unchanged). Default clean build remains; --reuse-cache explicitly allows local BuildKit reuse for development retry. Upstream commit and app locks unchanged; before/after ref checks retained. No image build verified remotely.

## Merchant Python dependency download interruption (2026-12-04)
User build at dfb7a37: base 5/5 completed in 221.1s, builder system packages completed in 88.0s; bench init cloned locked Frappe commit and resolved 210 packages, then uv timed out connecting to https://pypi.org/simple/hatchling/ after 3 retries; frappe-flow build dependency resolution failed (exit 167). Prior wkhtmltopdf interruption was overcome. No merchant image or merchant sites established. CI at dfb7a37 succeeded. New exact-match builder-step patch exports UV_HTTP_CONNECT_TIMEOUT=45, UV_HTTP_TIMEOUT=120, UV_HTTP_RETRIES=8, UV_CONCURRENT_DOWNLOADS=4, UV_CONCURRENT_BUILDS=2. With --reuse-cache, a uid=1000 private BuildKit cache mount preserves uv packages across retries; UV_LINK_MODE=copy prevents dependency on mounted cache at runtime. Base recipe unchanged from prior revision; completed layers may be reused. No changes to TLS verification, package index, app locks or main. See https://docs.astral.sh/uv/reference/environment/ and https://docs.astral.sh/uv/guides/integration/docker/. Native merchant build still pending; CI is offline only.
