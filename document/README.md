# Shopono Engineering Knowledge Base

**Start here for developers and AI agents.** Language: English for portable engineering context; Persian product overview below. Reviewed source commit `224b516146e41843f8ab2f9491e1dc95670f11da` (2026-12-01), phase-zero local infrastructure changes; full Docker runtime not verified.

Shopono یک فروشگاه‌ساز SaaS خودمیزبان است، نه مارکت‌پلیس. هسته مشترک Frappe/ERPNext، دیتابیس مستقل هر فروشگاه، مدیریت مرکزی و بومی‌سازی ایران هدف پروژه است. زیرساخت محلی فاز صفر اصلاح شده، ولی اجرای کامل Docker و کنترل‌پلین SaaS هنوز تأیید نشده‌اند.

## Read by task (progressive disclosure)

| Task | Read in order |
|---|---|
| New contributor / AI session | [AI context](AI-CONTEXT.md), [status](status.md), [project map](project-map.json) |
| Docker / setup / incidents | [architecture](architecture.md), [operations](operations.md), [testing](testing.md) |
| Tenant isolation / security | [architecture](architecture.md), [security](security.md), [decisions](decisions.md), [testing](testing.md) |
| SaaS feature / new module | [product](product.md), [contracts](contracts.md), [roadmap](roadmap.md), [decisions](decisions.md) |
| Change dependencies | [stack](stack.md), [sources](sources.md), [testing](testing.md) |
| Document / review / handoff | [contributing](contributing.md), [sources](sources.md) |

## Knowledge inventory

- [AI-CONTEXT.md](AI-CONTEXT.md): compact, stable orientation.
- [project-map.json](project-map.json): paths, responsibilities, task routes, snapshot fingerprints.
- [status.md](status.md): verified source facts, open issues and unknowns.
- [product.md](product.md): personas, goals, MVP and exclusions.
- [architecture.md](architecture.md): C4-inspired diagrams and boundaries.
- [stack.md](stack.md): dependency versions and upstream evidence.
- [contracts.md](contracts.md): actual interfaces and proposed domain contracts.
- [operations.md](operations.md): safe operational runbook.
- [security.md](security.md): threats and acceptance scenarios.
- [testing.md](testing.md): evidence-based verification plan.
- [roadmap.md](roadmap.md): dependency-ordered backlog.
- [decisions.md](decisions.md): lightweight architecture decision records.
- [contributing.md](contributing.md): workflow, ownership and freshness.
- [sources.md](sources.md): authoritative references and optional tools.
- [tools/context.py](tools/context.py): local checker, routing and context export.

## Zero-dependency tooling

From the repository root (Python 3.9+ and Git):

```bash
python3 document/tools/context.py --check
python3 document/tools/context.py --route tenant
python3 document/tools/context.py --pack > /tmp/shopono-context.md
```

The check compares reviewed Git blob fingerprints against tracked source files and validates local Markdown links and map references. A failed check means review/update docs, not that the application necessarily fails. Export uses only an explicit allowlist of documentation files; inspect the result before sharing. Never add secrets to docs. No paid service, vector database, or AI-specific runtime is required.

## Truth hierarchy

Source and tests describe actual behavior. Runtime claims need execution evidence. Decisions explain rationale; proposals are not implementation. Status labels: **observed**, **verified runtime**, **proposed**, **unknown**. These docs are a starting map, not authority to skip relevant source inspection.

## Product-specific routes
- [Shop engine assessment](shop-engine-evaluation.md): evidence, security blockers and acceptance matrix.
- [Theme engine](theme-engine.md): product requirements and proposed design.
- [Control plane](control-plane.md): super-admin, data boundaries and authorization design.
- [Isolated lab runbook](../infrastructure/labs/shop/README.md): experimental one-Site test environment.

## Native platform MVP
Read [control-plane](control-plane.md) for implemented scope, local install and operator commands. App source: ../infrastructure/apps/commerce_platform/; platform launch: infrastructure/scripts/platform-dev.py. Do not confuse the isolated experimental Shop lab with the separate platform Site or shared merchant baseline.

## A1/B1 execution
[A1 stabilization and B1 local acceptance](a1-b1.md) is the current handoff and pass/fail matrix. Use the existing worktree paths, not the parent directory which is not a Git repository.

## Six-phase integration first increment (2026-12-04)
See [execution and acceptance](six-phase-execution.md) and [30-task checklist](six-phase-gates.json). A1 local evidence preserved, A3 V2 frontend source integrated, guarded host worker, draft theme/plan registry, merchant identity reservation, tenant security probes and Iran money utilities added. No complete SaaS, production, subscriptions, owner account handoff or payment claims. New source/runtime acceptance remains pending.

## TODO refresh — 2026-12-04
Integration commit 3b965d2: backend CI 47235758553 and A3 frontend CI 47235758545 both completed successfully. Backend validator step includes document/tools/context.py --check; frontend workflow succeeded. This does not establish new local runtime behavior. The [TODO](TODO.md) and [machine-readable checklist](six-phase-gates.json) now record 1 source-scoped verified integration, 1 CI-passed implementation awaiting runtime, 12 partial and 16 pending tasks, with next actions. Main remains unchanged; no deployment or migration authorized.

## A3 V3 cinematic hero (separate branch, 2026-12-04)
See [V3 cinematic design and acceptance](frontend/v3-cinematic.md). Original scroll-driven storefront exploded view, using existing Motion + CSS perspective with no new dependencies. Preserves A1/A3 routes and backend; static fallback for mobile/reduced motion/pause. Source implemented, new CI and local browser/visual review pending. This is a separate creative branch; six-phase integration and main are unchanged.

## Authorized consolidation — 2026-12-04
User explicitly requested merging all branches into main. Consolidation candidate uses V3 e9ba1972f536bb86c06321e50e5e7517b788647c, which already contains the full ancestry of all nine development/docs branches and previous main 23691fe. The historical connector write-test branch 9d865da has zero net changed files (temporary file created, modified and removed); its ancestry is included without adding test artifacts. Existing source tree retained, only documentation updated. This consolidation is not a production release: V3 browser/CI acceptance, worker live creation for queued job 640rgref4d, authenticated isolation, and all outstanding six-phase gates remain open. No manual deployment, migrations, volume changes or branch deletion authorized. Git-connected deployment settings could not be verified (Vercel team access denied). Local full checkout/context.py execution blocked by DNS in the assistant environment; verify actual source fingerprint set against Git tree and run context.py locally/CI. Prior tests are historical evidence, not proof of this revision. The authoritative branch is main once the consolidation commit is merged.

## Official homepage landing collection — 2026-12-05
Source 6fc74c86217695cf8232e19fa553f70c9abf0d15 adds three alternative public homepage designs, design switcher and gallery while retaining V3 at /. See [landing collection](frontend/landing-collection.md). Static preview only; no tenant or backend changes, no new dependencies, no default selection persistence. Tests authored, execution pending. Separate branch from main; Mega reference theme remains on its own branch.

## Orbit cinematic landing — 2026-12-05
Source 2b2dc4ab2dfc860fba8858d5f8553cbb3eb03531 adds the fifth official homepage option, Orbit, with procedural React Three Fiber/WebGL layers, four scroll chapters, pointer tilt, accessible static fallback, existing conversion routes and tests. See [Orbit creative direction](frontend/orbit.md). Prior four designs and canonical V3 retained. No backend, tenant, dependencies or deployment changes; actual GPU/visual/performance acceptance remains pending.

## Mega reference theme first increment — 2026-12-04
Source 5881638133ed729502eea33516b0ffe6b60ebad2 adds a Persian RTL retail reference theme, 22 typed settings, 13 logical views, eight read and eight action identifiers, fixture-only catalog/cart, visual controls and in-memory draft/published snapshots. See [Mega theme](mega-theme.md). No native Builder export/import, tenant persistence, real commerce adapter, merchant authorization or actual checkout. No dependency, Docker, existing Site or main changes. New tests authored; CI/local execution pending.


## V4 Orbit independent landing (2026-12-05)
See [V4 design and review](frontend/v4-orbit.md). Separate static preview at /landing/index.html, without changes to the existing homepage, infrastructure, product endpoints or dependencies. Source implemented; CI and browser review pending. No production release authorized.


V4 follow-up: user chose faithful Resonance visual reuse over Orbit; same preview route now contains the adapted cinematic source, original Shopono visuals and motion/audio/cursor controls. See [V4 design](frontend/v4-orbit.md). No merge/deploy.

## All-branch consolidation — 2026-12-05
User explicitly authorized merging all Shopono branches into main. Integrated landing collection and React/WebGL Orbit (canonical V3 at /, gallery /landings/, Orbit /landings/orbit/), standalone Resonance V4 at /landing/index.html, Mega fixture theme at /theme-lab/mega/, and worker/local acceptance evidence. The latest V4 replaces its earlier standalone green design as requested on that branch; its history is retained. Real merge parents preserve all reviewed branch histories; no infrastructure, tenant DB, dependencies or volumes changed. No deployment initiated manually; Git-connected auto-deployment settings remain unverified. Historical 88-test local acceptance applies to the earlier main, not this integration. Latest Orbit CI 47562236400 passed backend/context check; frontend CI 47562236420 passed unit tests and static export but had 20 browser passes, 3 skips and 1 failure: V3 desktop document horizontal overflow of 35 px after pause. The regression remains open; no test was weakened. Mega and Resonance combined runtime acceptance is pending. Compared all 46 changed source paths against the source map, verified changed branch blob fingerprints, no deleted files or infrastructure changes. Full local context.py execution blocked by sandbox GitHub DNS; run the actual checker and combined frontend CI before release. This is a source consolidation, not production acceptance.


## Nine-design restoration — 2026-12-05
Restored V1 Classic, original V2 Creative and green standalone from Git history, registered existing Resonance; V3 remains canonical. Nine unique designs available in source. Independent branch development/restore-nine-landings based on b6007f0; no main or deployment change. Source consistency and browser acceptance pending; known V3 pause overflow remains unverified. See [landing collection](frontend/landing-collection.md).


## Ten-landing source integration — 2026-12-06
User explicitly requested merging new branches and registering new landing designs. Integrate both restoration head 951e9703 and Orbit Lab head ba0ac7a with real merge ancestry at 429fe8e. Single catalog now has ten unique concepts, including independent bilingual Orbit Lab at /lab/index.html, separate from React Orbit and green/Resonance archives. Retain canonical V3 and all nine earlier routes; lab HTML adds return-to-gallery link, assets preserved. Six generated Next alternatives and three standalone documents; illustrative preview art. Prior CI 47565446372: 30 browser passes, 3 skipped, 3 failed (two gallery traversal timeouts, V3 paused document overflow 35px). Orbit Lab CI 47565156461: 26 passed, 3 skipped, 3 failed (two React hydration errors collected during gallery/Lab navigation and same V3 overflow). Split gallery checks per route and select cards by exact href, retain existing assertions. Motion shell renders static SSR/hydration state then reads reduced-motion preference on mount; scoped decorative containment changes are candidate V3 mitigation, not verified until CI. No dependency, backend, tenant, data or manual deployment changes. Combined CI pending; source consolidation is not production certification. See [collection](frontend/landing-collection.md) and [Orbit Lab](frontend/orbit-lab.md).

## Orbit Lab independent landing — 2026-12-05
Source ebe216aff8dc2e22c04739f0cfb5bfa2da713a36: add a sixth independent design experiment, linked from /landings/ at /lab/index.html (also /lab/ on the static preview server). Canonical homepage, five existing gallery designs, React Orbit, Resonance, Mega theme and backend remain unchanged. No new dependencies, tenant access, user data or real checkout. Standalone build and two local Node tests passed; Chromium DOM-injected source checks passed at 1440x900, 820x1180 and 393x852 for themes, colors, viewport, language/direction, overflow, motion pause and fallback; WebGL unavailable in this sandbox. This does not verify actual URL/static export routing, real GPU rendering, full Next build, integrated CI or performance. The previous V3 pause overflow remains an open historical regression. See [Orbit Lab design and acceptance](frontend/orbit-lab.md). New topic branch only; no manual deployment or merge.

## Orbit Lab cinematic motion upgrade — 2026-12-06
User reported that the independent Orbit Lab felt static. Prior source rendered motion only when WebGL was available and left a flat, static fallback. Source 3a2afbd24ee02381f2126cde92d548533f29d3ac replaces that fallback with a five-ring CSS perspective scene and six-faced core, driven alongside the enhanced WebGL shader by one reversible four-chapter controller. Native scrolling, pointer response, kinetic headings, on-view entrances, optical scanning, progress indicator, studio transitions and tilt, cursor accent, and animated architecture signals. Motion pause/reduced-motion, offscreen and hidden-document behavior preserved; no new dependencies, backend access, tenant data or deployment. Shared MotionShell now uses a stable server snapshot for reduced-motion preference to address suspected gallery hydration mismatch (no canonical hero/page redesign). CI on ba0ac7a: phase-zero/context passed; frontend install/unit/export passed, browser 26 passed/3 skipped/3 failed (two gallery hydration errors #418 and existing V3 35px overflow). New unit and forced no-WebGL motion regression tests added, not yet run on the new commit. See [Orbit Lab](frontend/orbit-lab.md). Full local checkout blocked by GitHub DNS, use CI; real device GPU and visual/performance measurements pending. Main unchanged.

## Orbit Lab Persian-first scroll experience — 2026-12-06
User requested Persian RTL, suitable font and varied continuous scroll animations. Source d81b67a1433a0aa038d3f60237a561eb35b0ae60 sets Persian/RTL in the static HTML before JS, retains an English toggle and localizes the storefront preview and accessible control names. Uses already pinned @fontsource-variable/vazirmatn 5.3.0 (OFL), copied with package CSS and license into ignored public/lab/fonts during Next config and npm pretest, no new dependency or CDN. Adds an independent journey section and brand-world gallery, six distinct post-hero scroll scenes (manifesto wipe, staggered 3D assembly, studio, sticky horizontal RTL gallery, network, closing glow) coordinated by existing frame loop with mobile/paused static gallery. Previous f88a4f0 CI: phase-zero/context passed; frontend install/unit/export passed, browser 30 passed, 3 skipped, 1 failed (pre-existing V3 desktop 35px overflow; all six Orbit Lab tests and hydration fix passed). New font, no-JS RTL, progress, motion and gallery tests authored, execution pending. No new backend, tenant access, canonical landing redesign, main merge or deployment. See [Orbit Lab](frontend/orbit-lab.md).

## Orbit Lab visible-element scroll timing — 2026-12-06
User reported that some animations finished before their content became visible. Source d2d733a9c522472a6a40b036f51710bdba89bc4b replaces section-entry timers with reversible per-element scroll progress measured against stable layout offsets and the viewport below the sticky navigation. Starts at 76% of usable viewport height, finishes at 25%, with a bottom-of-page cap. Separate heading, copy, cards, preview, network and gallery-object channels; staggered desktop cards; three centered hold windows in a longer desktop gallery; mobile gallery uses actual individual object positions. Decorative loops and hero idle rendering are visibility-gated; the old once-only reveal observer is removed. No scroll locking, new dependency or changed canonical page. Previous 7e2fde6 CI: phase-zero/context passed; install/unit/static export passed; browser 34 passed, 3 skipped, 1 failed (historical V3 desktop 35px overflow; all ten Orbit Lab browser cases passed). New unit and browser regression coverage checks offscreen wait, paused loops, intermediate matrices, reverse scrolling and each gallery dwell; new CI pending. Full local checkout unavailable in authoring sandbox; real device timing/performance and GPU appearance remain unverified. See [Orbit Lab](frontend/orbit-lab.md). No merge/deploy.

## Orbit Lab photographic horizontal gallery — 2026-12-06
User requested a conspicuous horizontal/scroll-driven section plus original pictures and icons. Source d019611df5f4ce55b4120cffc372316cce970160 adds three generated product photographs, locally optimized to 1440x810 WebP (FORM 91,200 bytes; NOIR 57,824; TERRA 101,742; total 250,766 bytes), and seven original SVG icons. Each image Git blob was verified byte-for-byte against the locally computed Git hash. Images are illustrative generated concept artwork, not photographs of real Shopono inventory. Assets are tracked under frontend/public/lab/assets and reused in the interactive storefront. Desktop pinned gallery operates at viewport >=860x520 with motion enabled, with three centered holds, image perspective/zoom and RTL travel. Narrow or short screens use a native horizontal snap rail with touch/trackpad and direct selection; each future card's local progress is gated by horizontal overlap. Pause/reduced-motion/no-JS retain normal static flow. Direct world-selection controls use native scrolling, no wheel interception. Shared local preview server recognizes WebP MIME. No new dependency, data access, tenant or canonical redesign. Previous f3acffa CI: phase-zero/context passed; frontend install/unit/export passed, browser 38 passed, 3 skipped, 1 failed (historical V3 desktop 35px overflow; all fourteen Orbit Lab cases passed). New asset header/size, browser decode and centering tests authored; latest runtime/visual acceptance pending. See [Orbit Lab](frontend/orbit-lab.md). No merge/deploy.

## December 6 landing integration
Preserve all existing routes and the classic motion-free shell. Orbit Lab now uses the Persian-first photographic gallery and exact gallery-link selectors with a return link. Combined acceptance remains pending; no backend or tenant changes.

## Twelve-design consolidation — 2026-12-06
User requested all landing designs coexist and be usable. The canonical V3 `/` remains unchanged; `/landings/` and the existing design switch list twelve independent entries. The current `/landing/index.html` retains Night Walk gait, separate portrait scene, scroll sound and the responsive morphing navigation plus its related pages (f81bb57). Original copper Resonance from main is preserved under `/landing-resonance-original/index.html`; the ultramarine Sensory variant (8bcd873) and its four related pages retain separate CSS/JS and assets under `/landing-sensory/index.html`. Both archived implementations retain their original regression suites adapted to the new paths; no replacement of the current Night Walk. Orbit Lab (42d0a8e) keeps Persian-first RTL, font preparation, photographic horizontal gallery and return link. Classic keeps its static SSR/hydration-aware motion shell. Real merge parents include both independent branch heads; gallery assertions now enumerate 12 distinct routes. No backend, data, dependencies or manual deployment changes. Source integration is not runtime acceptance. Full local checkout blocked by GitHub DNS; combined CI enabled for the integration branch. Historical V3 paused desktop overflow and audio/GPU/visual acceptance remain open until verified.

## Three-panel foundation — 2026-12-06
On topic branch development/three-panel-foundation, based on the integrated twelve-landing revision 38ca209. Source adds a bounded native platform onboarding overview (owner identity reservation boolean only, draft plan/theme counts) and an optional tenant-only commerce_merchant Frappe app: /shopono-merchant for permitted System Users with permission-filtered recent Item, Sales Order, Customer and Warehouse lists; /shopono-account for Customer Website Users with native portal links. No customer data duplication, privileged cross-site queries, role grants, actual billing, new dependency or public deployment. Existing merchant Docker image and Sites are unchanged; installation, HTTP authorization, customer document ownership and native checkout acceptance are pending. New offline authorization tests and a native platform overview test are authored. See [panel foundation](panel-foundation.md). Full role-specific admin functionality, merchant owner handoff, staff permissions, theme persistence, payment and actual checkout remain open. No main merge or existing Site migration.

## Dedicated merchant admin UI — 2026-12-06
User requested professional UI/UX only, preserving existing merchant capabilities and merging to main. The existing /shopono-merchant route now has a dedicated Persian RTL full-width layout, responsive navigation, four permission-filtered recent-record modules, honest bounded counts, accessible empty states, quick actions and local record search. Native ERPNext list/form destinations and Desk fallback remain; no synthetic KPI, chart, subscription, new commerce API or role grants. Frappe v16.61.0 TemplatePage normalizes hyphens to underscores when locating Python controllers; both merchant and customer controllers renamed to match, keeping their code and no-cache guard unchanged. This corrects a source-discovery defect; native HTTP authorization remains a live acceptance gate. The earlier panel-lab startup fix is included to preserve the user-tested local launcher. User reported reaching the login page on the local lab; authenticated access and full smoke output have not been independently confirmed. Added offline controller discovery and role regression plus a separate synthetic Jinja/Chromium workflow; test-only dependencies, no new production dependency. See [merchant admin UI](merchant-admin-ui.md). No schema, DB, existing volumes, customer design, platform design or manual deployment changes.
