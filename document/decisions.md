# Architecture decision records

Status: lightweight MADR-inspired records. Observed direction is inferred from baseline and product goal; proposed records require maintainer approval before major implementation.

## ADR-001 — shared Bench and database per Site
Status: observed direction. Context: merchant data independence with one maintainable codebase. Decision: use Frappe Site boundary rather than shared table tenant_id or per-merchant fork. Consequences: easier schema separation and backup; shared resource contention remains; test isolation.

## ADR-002 — separate platform and merchant data
Status: proposed, consistent with infrastructure README. Decision: central platform Site holds tenant metadata; tenant commerce records stay in tenant Sites. Alternatives: central DB containing all orders, or fully independent systems. Consequences: need audited cross-site support and privileged provisioner; avoid global DB credentials in public code.

## ADR-003 — upstream custom-image pattern
Status: proposed. Decision: use official frappe_docker build and pinned app refs; prefer upstream conventions over manual live installs. Consequences: reproducibility and upgrades improve, initial compatibility testing required.

## ADR-004 — lean control plane informed by Press
Status: proposed. Decision: study Press patterns rather than install all Press by default. Alternatives: full Press deployment, greenfield orchestration. Consequences: smaller MVP, but implement lifecycle safeguards; AGPL obligations require review if copying code.

## ADR-005 — docs-as-code and progressive context
Status: implemented by this documentation change, pending merge. Decision: Markdown in document/, root AGENTS.md, task routes, machine map and freshness checks; optional external tooling. Alternatives: giant prompt, external wiki, vector DB first. Consequences: portable, no paid dependency, requires doc updates alongside code.

## ADR template
Title / status (proposed, accepted, superseded) / date / context / decision / considered alternatives / consequences / validation / supersedes or links. Never rewrite historical rationale silently.

## ADR-006 — isolate phase-zero development stack
Status: implemented in development branch, runtime unverified. Decision: fresh Compose project shopono-phase-zero, loopback port 8090, no automatic old-volume adoption; privileged manual provisioning service, ready marker, shared baked image, strict local host routing. Consequences: old environment remains separate; custom domains/TLS require future design. Candidate upstream refs checked before/after build; no fully immutable transitive lock yet. Acceptance R1–R6 in testing.md.

## ADR-007 — evaluate Shop before choosing the storefront engine
Status: experiment implemented; final engine decision pending. Frappe Shop at fb3282081c50ad2d3d04963e8de1bf94b614547e implements visual Builder pages, merchant admin and theme switching, but is upstream preview and requires bench-wide safe_exec. Keep existing Webshop unchanged. Test Shop only in dedicated single-site Compose project with private synthetic data. Reject shared-tenant deployment until safe data-binding and role controls are demonstrated. Alternatives: Webshop + custom theme layer; Shop with upstream improvements. See [evaluation](shop-engine-evaluation.md).

## ADR-008 — native Frappe control plane and local operator boundary
Status: implemented first MVP, runtime unverified. Separate Frappe-only platform DB/Bench, native DocTypes and Desk Page with platform-specific roles, local explicit operator CLI for privileged work. Web APIs never execute shell, no remote access to Docker. Use existing Webshop baseline for local provisioning verification while Shop safety gates remain open. Provisioned is a local readiness state, not public active. Defer real suspension/deletion and automated worker reconciliation until actual routing and security semantics are designed.

## ADR-009 — staged acceptance before automation
Use one safe local B1 script for read-only inspection, opt-in native tests on a fresh isolated DB, and explicit two-store provisioning against a pre-existing, verified Webshop baseline. No mutation of live Shop lab; no test runner on existing control-plane DB. No secrets in report. Native tests and live DB grant checks are gates, not assumed successful. Do not begin unattended privileged provisioning until lifecycle and crash recovery boundaries are reviewed.

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.

## Worker queue decoding fix — 2026-12-04
User report at e728812: context.py --check passed (110 source files, 11 routes, 28 pack entries); read-only worker stopped with JSONDecodeError. No --apply/--watch used; no provision attempt. Actual failing stage was not logged, and queue emptiness is not yet verified. Pinned [Frappe v16.61.0 execute implementation](https://github.com/frappe/frappe/blob/v16.61.0/frappe/commands/utils.py) prints results only when truthy, so an empty list yields no JSON. Replaced only worker queue read with a fixed env/bin/python query in existing platform backend; explicitly initializes platform-dev.localhost, calls existing require_local, requires exact installed apps, reads bounded queued jobs, rolls back, emits {"jobs":[]} even for empty queue, destroys connection. Strict decoder rejects blank/malformed or invalid payloads and duplicate IDs, never assumes blank means empty. Safe stage labels distinguish preflight/queue failures; four regression tests added. No image rebuild or platform migration required. Retry read-only worker from updated worktree. Prior local 68 tests remain historical; new CI and local retry pending. No main changes.

## A3 V3 cinematic hero (separate branch, 2026-12-04)
See [V3 cinematic design and acceptance](frontend/v3-cinematic.md). Original scroll-driven storefront exploded view, using existing Motion + CSS perspective with no new dependencies. Preserves A1/A3 routes and backend; static fallback for mobile/reduced motion/pause. Source implemented, new CI and local browser/visual review pending. This is a separate creative branch; six-phase integration and main are unchanged.

## Authorized consolidation — 2026-12-04
User explicitly requested merging all branches into main. Consolidation candidate uses V3 e9ba1972f536bb86c06321e50e5e7517b788647c, which already contains the full ancestry of all nine development/docs branches and previous main 23691fe. The historical connector write-test branch 9d865da has zero net changed files (temporary file created, modified and removed); its ancestry is included without adding test artifacts. Existing source tree retained, only documentation updated. This consolidation is not a production release: V3 browser/CI acceptance, worker live creation for queued job 640rgref4d, authenticated isolation, and all outstanding six-phase gates remain open. No manual deployment, migrations, volume changes or branch deletion authorized. Git-connected deployment settings could not be verified (Vercel team access denied). Local full checkout/context.py execution blocked by DNS in the assistant environment; verify actual source fingerprint set against Git tree and run context.py locally/CI. Prior tests are historical evidence, not proof of this revision. The authoritative branch is main once the consolidation commit is merged.

## Official homepage landing collection — 2026-12-05
Source 6fc74c86217695cf8232e19fa553f70c9abf0d15 adds three alternative public homepage designs, design switcher and gallery while retaining V3 at /. See [landing collection](frontend/landing-collection.md). Static preview only; no tenant or backend changes, no new dependencies, no default selection persistence. Tests authored, execution pending. Separate branch from main; Mega reference theme remains on its own branch.

## Orbit cinematic landing — 2026-12-05
Source 2b2dc4ab2dfc860fba8858d5f8553cbb3eb03531 adds the fifth official homepage option, Orbit, with procedural React Three Fiber/WebGL layers, four scroll chapters, pointer tilt, accessible static fallback, existing conversion routes and tests. See [Orbit creative direction](frontend/orbit.md). Prior four designs and canonical V3 retained. No backend, tenant, dependencies or deployment changes; actual GPU/visual/performance acceptance remains pending.

## ADR — Mega reference schema and fixture-only editor
Status: implemented first increment on topic branch; native adapter proposed, not selected for production. Decision: separate declarative theme metadata/settings/bindings from renderer and synthetic commerce adapter; build lab inside existing static Next.js app without dependency or deployment changes. Use safe typed values, no arbitrary executable input. Considered direct Builder export and headless per-tenant frontend; neither is accepted until secure compatibility verified. Tenant database isolation and shared source remain unchanged. See [Mega theme](mega-theme.md) for gates.


## V4 Orbit independent landing (2026-12-05)
See [V4 design and review](frontend/v4-orbit.md). Separate static preview at /landing/index.html, without changes to the existing homepage, infrastructure, product endpoints or dependencies. Source implemented; CI and browser review pending. No production release authorized.


V4 follow-up: user chose faithful Resonance visual reuse over Orbit; same preview route now contains the adapted cinematic source, original Shopono visuals and motion/audio/cursor controls. See [V4 design](frontend/v4-orbit.md). No merge/deploy.

## All-branch consolidation — 2026-12-05
User explicitly authorized merging all Shopono branches into main. Integrated landing collection and React/WebGL Orbit (canonical V3 at /, gallery /landings/, Orbit /landings/orbit/), standalone Resonance V4 at /landing/index.html, Mega fixture theme at /theme-lab/mega/, and worker/local acceptance evidence. The latest V4 replaces its earlier standalone green design as requested on that branch; its history is retained. Real merge parents preserve all reviewed branch histories; no infrastructure, tenant DB, dependencies or volumes changed. No deployment initiated manually; Git-connected auto-deployment settings remain unverified. Historical 88-test local acceptance applies to the earlier main, not this integration. Latest Orbit CI 47562236400 passed backend/context check; frontend CI 47562236420 passed unit tests and static export but had 20 browser passes, 3 skips and 1 failure: V3 desktop document horizontal overflow of 35 px after pause. The regression remains open; no test was weakened. Mega and Resonance combined runtime acceptance is pending. Compared all 46 changed source paths against the source map, verified changed branch blob fingerprints, no deleted files or infrastructure changes. Full local context.py execution blocked by sandbox GitHub DNS; run the actual checker and combined frontend CI before release. This is a source consolidation, not production acceptance.

## ADR — isolate Orbit Lab as a static design experiment (2026-12-05)
Use a separate public document and native WebGL instead of adding dependencies or changing the canonical marketing shell. Link from the existing gallery only; keep the five shared landing variants and production paths intact. Directory-index alias is supported by the existing local static preview server; explicit /lab/index.html is the portable entrypoint. No privileged interfaces, tenant data, storage, deployment or business behavior. See [Orbit Lab](frontend/orbit-lab.md) for evidence and pending gates.

## ADR — Dual-renderer Orbit Lab choreography (2026-12-06)
Use one reversible native animation controller for WebGL and CSS perspective rather than a GPU-only experience or a second animation framework. Keep semantic HTML and reduced-motion behavior; render CSS 3D when WebGL cannot initialize or is lost. No dependencies or tenant boundary changes. Shared motion preference uses consistent server/client initial snapshot; hydration fix requires CI confirmation. See [Orbit Lab](frontend/orbit-lab.md).

## ADR — Persian-first isolated design experiment (2026-12-06)
Serve Persian RTL in static markup, keep bilingual option, and reuse the pinned OFL Vazirmatn package through local build asset preparation. Distinct scroll chapters share the existing controller and static fallback, no extra dependencies or cross-tenant access. Generated font files ignored; package license copied. Preserve canonical homepage and previous designs. See [Orbit Lab](frontend/orbit-lab.md).

## ADR — Element-local visible scroll timing (2026-12-06)
Use stable per-target layout offsets and actual visible viewport instead of once-only section timers; native reversible scrubbing, visibility-gated loops and centered gallery dwell windows. Do not lock scroll or add dependencies. See [Orbit Lab](frontend/orbit-lab.md) for acceptance and timing limits.

## ADR — Local original image assets and native responsive horizontal gallery (2026-12-06)
Keep generated concept imagery and original SVG icons in the isolated lab tree, optimized and fingerprinted; avoid runtime stock/CDN access. Use desktop scroll-scrub holds and a native mobile snap rail with direct accessible selection rather than intercepting wheel/touch events. Keep no-JS/reduced-motion static flow. See [Orbit Lab](frontend/orbit-lab.md).
