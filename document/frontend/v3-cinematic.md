# A3 V3 — Cinematic storefront (2026-12-04)

## Reference research and choice

User supplied five screenshots of 1367 Studio showing a scroll-linked turn, camera push-in, orange visor close-up and orange section transition. Implementation technology of that website remains unverified. Reference patterns:
- [Exploded Lens](https://github.com/wonjyou/exploded-lens): scroll-driven exploded product layers (inspiration only; no code/assets reused).
- [Basalt and Beam](https://github.com/Jeremy-Mironov/basalt-and-beam): sequential construction storytelling (inspiration only).
- [Motion useScroll](https://motion.dev/docs/react-use-scroll), [useTransform](https://motion.dev/docs/react-use-transform): existing React motion values and scroll offsets.
- [CSS preserve-3d](https://developer.mozilla.org/en-US/docs/Web/CSS/transform-style): depth and perspective.

Selected original storefront exploded-view rather than a human face, remote video, downloaded commercial model or copied agency page. Existing V2 uses Motion, Lenis and CSS; reuse Motion and local existing store preview artwork. New scene uses CSS 3D perspective, not real WebGL geometry or photorealistic video. No new dependency, CDN, tracking or paid assets. Keep Next.js static export and RTL. Existing Motion license is MIT; do not assume third-party reference assets reusable.

## Behavior
- Desktop (min 1000px, min 640px height, fine pointer, motion allowed): sticky scene over 300svh; normalized 0–1 scroll progress drives reversible transforms.
- 0–24%: angled storefront display rotates toward viewer.
- 24–50%: product catalog and control preview spread out from behind display.
- 50–74%: assembled visual story, then camera push-in.
- 74–100%: display grows and accent wash transitions into Ready/Studio/Custom band.
- Main CTA and design selection remain available. Existing four conceptual store previews, catalog, gallery, service routes and request flow retained. Management/chart art is illustrative, not live ERPNext data.
- Narrow/touch/short viewport, reduced motion or pause: static scene and normal page flow; no long pinned region. No WebGL required. No forced scroll snapping.
- Source: frontend/components/v3-hero.jsx, frontend/lib/cinematic.mjs, frontend/app/v3.css. Existing V2 torus no longer mounted in homepage; old component retained for reference. Public hero only, no tenant/provisioner changes.

## Acceptance
- Unit: exact keyframes, clamping, determinism and reverse sequence, chapter mapping.
- Playwright: desktop forward/reverse chapter, actual transform and sticky top, accent wash, pause; mobile/reduced-motion fallback, selection and no horizontal overflow. Existing V2 and public route regressions retained.
- Source inventory refreshed. Run context.py --check, npm ci, npm test, npm run build, npm run test:e2e.
- Actual visual quality and frame rate on user hardware not verified until local preview. CI runs cannot substitute for creative review. No claims of 60fps/Lighthouse score.
- Branch development/a3-v3-cinematic is based on six-phase integration at 59a2870; no main merge/deploy. Do not mix with live merchant worktree.

## Local preview
From existing integration worktree:
```bash
git fetch origin
git worktree add ../shopono-cinematic origin/development/a3-v3-cinematic
cd ../shopono-cinematic
python3 document/tools/context.py --check
cd frontend
npm ci
npm test
npx next dev --hostname 127.0.0.1 --port 3005
```
Open http://127.0.0.1:3005/ and scroll down/up. Port 3005 avoids collision with V2's 3004. Test desktop at 1440x900 and mobile at 393px, pause and reduced-motion. No backend migration needed.

## Authorized consolidation — 2026-12-04
User explicitly requested merging all branches into main. Consolidation candidate uses V3 e9ba1972f536bb86c06321e50e5e7517b788647c, which already contains the full ancestry of all nine development/docs branches and previous main 23691fe. The historical connector write-test branch 9d865da has zero net changed files (temporary file created, modified and removed); its ancestry is included without adding test artifacts. Existing source tree retained, only documentation updated. This consolidation is not a production release: V3 browser/CI acceptance, worker live creation for queued job 640rgref4d, authenticated isolation, and all outstanding six-phase gates remain open. No manual deployment, migrations, volume changes or branch deletion authorized. Git-connected deployment settings could not be verified (Vercel team access denied). Local full checkout/context.py execution blocked by DNS in the assistant environment; verify actual source fingerprint set against Git tree and run context.py locally/CI. Prior tests are historical evidence, not proof of this revision. The authoritative branch is main once the consolidation commit is merged.

## Local acceptance after consolidation — 2026-12-04
User report: Worker at 59a2870 passed expected-job guard, provisioned and verified worker-test-01.localhost (job 640rgref4d), printed Worker verified and returned [] on subsequent read-only queue query. Worker code requires Succeeded and attempt increment before success message; one-shot scope verified. Do not repeat this request, enable watch, or infer crash recovery/concurrency acceptance. Third Site grant isolation has not been independently probed; prior two-Site SELECT and zero-row write evidence remains valid. V3 at e9ba197 passed context.py --check (115 files, 11 routes, 29 pack entries), npm ci (48 installed, 49 audited, zero reported vulnerabilities), six unit tests, Next dev ready 336ms and GET / HTTP 200 in 382ms. User stopped server with Ctrl+C. Browser E2E, production build and visual/frame-rate review remain pending. Remote main ee04459 already contains all prior branches. Local main e1027dc fast-forward aborted because modified .gitignore and untracked AGENTS.md would be overwritten. Preserve both in a scoped stash or external backup, then fast-forward without overwriting ignored files; review rather than blindly pop stash. No local main update or full merged revision context check reported yet. No deployment, migration or volume change requested. This evidence-only update is prepared on a topic branch for review; existing main is not changed by it.

## Consolidated main acceptance suite — 2026-12-04
User-reported run from the synchronized main worktree: 62 infrastructure tests, 4 policy tests, 6 frontend unit tests and 16 Chromium browser tests passed (88 total, 0 failures, 2 intentional desktop/mobile applicability skips). context.py --check verified 115 source files, 11 routes, 29 pack entries; Compose model and nginx syntax passed. npm ci installed 48 packages and audit reported 0 vulnerabilities. Next.js 16.5.0 production static export compiled and generated 19/19 pages. Playwright Chromium desktop/mobile assertions include RTL/navigation, catalog/preview, local finder, internal routes, theme selection/gallery/pause, reduced motion, V3 forward/reverse sticky scroll and static mobile fallback. Browser suite completed in 6.2s. The printed FAIL inside the redaction test is intentional, and external home-directory lockfile/Pop!_OS browser fallback warnings did not prevent success. No fresh native Frappe, live tenant provisioning or authenticated tenant isolation suite was executed in this invocation. Static export is not canonical backend image or production deployment verification; real-device visual/performance review remains open. Prior local log confirmed ee04459; this run did not independently print HEAD. Existing evidence PR #11 updated only; no source, main, deployment, migration or volume changes.

## Integrated landing regression — 2026-12-05
CI at 4449a3a: backend passed (47562030355); frontend 47562030448 passed unit tests and static export, Chromium 20 passed, 3 skipped, 1 failed. Failure was V3 desktop document horizontal overflow after pause, not an Orbit chapter failure. Source 4850a508ca6553b641427ec168b4f0e3b1556c74 adds explicit static transforms and scoped decorative stage clipping; clears story preview transforms when paused, and asserts settled document overflow plus transform reset without dropping the original assertion. Cause is suspected stale animation/layout state, not independently isolated by a trace. New CI pending. No claim of full browser acceptance until a passing result.
