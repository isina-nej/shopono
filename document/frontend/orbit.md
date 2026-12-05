# Orbit — creative direction and implementation
Source 2b2dc4ab2dfc860fba8858d5f8553cbb3eb03531. Status: implemented source, browser/GPU acceptance pending. Fifth public Shopono landing at /landings/orbit/, based on the existing landing collection. Canonical / retains V3. No tenant storefront, Mega, database, Docker, deployment or new dependency changes.

## Strategy and information architecture
Position Shopono as an independent-store design and commerce platform rather than a marketplace. Audience: Iranian first-time merchants, growing brands, and bespoke customers. Narrative: hero with direct catalog and local brief links; four chapters (identity, design, independence, start); brand principles; four existing synthetic store concepts; Ready/Studio/Custom service comparison; FAQ; final local needs assessment. Every CTA is an existing route; do not imply real purchase, onboarding, analytics or checkout.

## Visual identity
Deep green graphite #101a1a, moss #33473e, off-white #ecf0e2, lime #c8ed98, muted peach and periwinkle chapter accents. Local Vazirmatn font; compact display type, mono English labels, RTL text, metallic procedural three-layer sculpture. Design metaphor: interface, commerce logic and infrastructure. No external asset URLs or copyrighted reference artwork.

## Motion and interaction
| Interaction | Implementation | Purpose |
|---|---|---|
| Scroll narrative | Desktop eligible WebGL2; sticky 270svh hero; four chapter boundaries and interpolated pose | Reveal the product in digestible stages without forcing a video |
| Exploded sculpture | Three stacked slabs separate and recombine; rotation and scale from bounded deterministic progress | Show layered composition and separation |
| Chapter accents | Materials and poster update with chapter | Orient user in the story |
| Pointer response | Fine-pointer tilt with damping; toggle | Add depth and agency, not navigation |
| Chapter buttons | Native keyboard buttons with aria-pressed, active desktop scroll seek and static content selection | Allow skipping and equivalent non-GPU interaction |
| Pause | Existing global motion control unmounts scene and removes pinning | User control and motion sensitivity |
| Gallery hover | Small lift and border, disabled for reduced motion | Clarify linked previews |

## Architecture
[orbit.mjs](../../frontend/lib/orbit.mjs): pure chapter/pose data. [orbit-scene.jsx](../../frontend/components/orbit-scene.jsx): existing React Three Fiber + Three; procedural geometry, no texture downloads, DPR capped at 1.5, low-power preference, damped motion, context loss listener. [orbit-landing.jsx](../../frontend/components/orbit-landing.jsx): lazy client-only WebGL scene, SSR SVG poster, error boundary, media query and WebGL capability probe, intersection observer unmounts canvas offscreen, standard HTML CTA and content. [orbit.css](../../frontend/components/orbit.css): responsive CSS, focus and reduced-motion handling. Existing Motion and Lenis retained. No new dependencies.

## Responsive and accessibility
Desktop >=900px wide, >=760px high and fine pointer with supported WebGL2 can enable cinematic scrolling; mobile/coarse pointer, reduced motion, paused or failed WebGL use the static poster and manual chapter controls. Content and navigation remain HTML; decorative canvas/SVG hidden from assistive technology. Keyboard focus, 44px chapter controls, no forced pointer interaction, no audio. WCAG AA target, not a certification. Verify actual contrast, zoom, short desktop viewport, screen readers and touch devices. Static poster remains behind scene while loading; no loading gate to content.

## Implementation roadmap / acceptance
1. Implemented: design, information architecture, deterministic scene poses, procedural WebGL scene, fallback, navigation and tests.
2. Run root context.py --check; frontend npm ci, npm test, npm run build, npx playwright install chromium, npm run test:e2e. Unit tests cover finite bounded deterministic poses and chapter routes. Browser tests cover reduced motion, manual chapters, CTA, overflow and pause. GPU rendering quality not asserted by CI fallback tests.
3. Real-device verification: desktop WebGL scene, scroll forward/reverse, pointer response, tab navigation, context loss recovery, 200% zoom, mobile and small-height screens. Measure Lighthouse, LCP <=2.5s, CLS <=0.1, INP <=200ms and target 60fps on capable desktop; targets not observed results. Profile GPU and memory before shipping.
4. Production conversion: only after approved backend and privacy/consent policy, measure catalog clicks, demo views, brief completions and real qualified requests. No invented KPIs or analytics collection in this prototype.
5. Owner chooses preferred homepage; merge and deployment require explicit approval.

Run preview at http://127.0.0.1:3008/landings/orbit/ using npx next dev --hostname 127.0.0.1 --port 3008.

Follow-up source 99d4f5c940e1b4bc8745c697b8dea847f9de4bdf: frontend CI push trigger now includes the two landing branches; short desktop viewports use static mode to avoid clipping pinned controls. No registration claim is made for the brand.

## Orbit CI correction — 2026-12-05
GitHub frontend run 47558432689 on 52e615a failed 1 of 9 unit tests: floating-point interpolation at the final pose produced a spread outside the exact bound. Build and browser steps skipped. Backend workflow 47558432684 passed (includes context.py check). Source b95717778f2e11790eb3363a58895e2674e5982f returns exact endpoint copies and clamps interpolation to segment bounds; regression test scans 10,001 progress values. New CI pending. No test removed or relaxed. User requested adding Orbit to the landing collection; preserve V3 as canonical and keep main/deployment separate.

## Integrated landing regression — 2026-12-05
CI at 4449a3a: backend passed (47562030355); frontend 47562030448 passed unit tests and static export, Chromium 20 passed, 3 skipped, 1 failed. Failure was V3 desktop document horizontal overflow after pause, not an Orbit chapter failure. Source 4850a508ca6553b641427ec168b4f0e3b1556c74 adds explicit static transforms and scoped decorative stage clipping; clears story preview transforms when paused, and asserts settled document overflow plus transform reset without dropping the original assertion. Cause is suspected stale animation/layout state, not independently isolated by a trace. New CI pending. No claim of full browser acceptance until a passing result.
