# Orbit Lab — Commerce in Orbit (2026-12-05)

## Scope and design
Standalone design experiment, not a replacement for canonical V3 at /, React Orbit at /landings/orbit/, or Resonance at /landing/index.html. The existing five official designs remain intact. The dedicated gallery page adds a link to /lab/index.html; the static preview server also resolves /lab/ to that directory index. Direct filename is the portable entrypoint for Next development and static hosts; verify host-specific directory routing before release. Main homepage source, layout, shared collection and existing routes are unchanged.

Original dark editorial concept with acid-lime accents, architectural exploded-ring visual, three synthetic storefronts (FORM, NOIR, TERRA), accent swatches, desktop/mobile preview, bilingual EN/FA and RTL, central control-plane diagram, native scrolling, keyboard-operated controls, and motion pause. No claims of a live design editor or merchant provisioning. No new dependencies: HTML/CSS, native ES modules and WebGL 1 with procedural mesh and original GLSL shaders. No remote assets, third-party tracking, network API, persistence or personal data. The only external link is the public project repository.

## Implementation and evidence
- Source ebe216aff8dc2e22c04739f0cfb5bfa2da713a36, based on consolidated main b6007f001f851f543704b3acb8d367e9ae8226a9. Assets in frontend/public/lab/, isolated document and CSS; browser lifecycle in src/main.js, geometry and shader setup/disposal in src/orbit.js.
- Standalone static build passed; both new Node tests passed locally on the exact source asset hashes (unit-test blob 073b45da2b2d1cf6dc3ed1037c45a1c313d9b3a4). JavaScript syntax, internal anchor IDs, referenced assets and noindex checked.
- Actual headless Chromium at 1440x900, 820x1180, 393x852: local DOM-injected HTML/CSS/JS (because navigation is blocked in sandbox), theme switching, accent selection, mobile preview, EN/FA direction, horizontal overflow, mobile menu/Escape where applicable, reduced-motion default and pause/resume passed; no uncaught JS errors. Desktop and mobile full-page fallback screenshots inspected. No WebGL context available even with software-renderer flags. GPU/shader output and real navigation not verified.
- New Playwright tests exercise gallery link, explicit file/directory routes on static preview, WebGL conditional/fallback, controls, return to canonical home and screenshots. Authored, not executed here against Next export. Existing frontend CI and V3 regression tests retained; no test disabled.
- Full checkout blocked by GitHub DNS in sandbox. Source inventory verified against GitHub recursive tree; context.py --check must run in checkout/CI. No Lighthouse, real-device FPS, full accessibility audit, production hosting verification or deployment claim.

## Preview and gates
From a fresh topic worktree:
```sh
git fetch origin
git worktree add ../shopono-orbit-lab origin/development/landing-orbit-lab
cd ../shopono-orbit-lab
python3 document/tools/context.py --check
cd frontend
npm ci
npm test
npm run build
npm run preview
```
Open http://127.0.0.1:3004/lab/ or http://127.0.0.1:3004/lab/index.html. Existing / and /landings/ remain available. Stop preview before running `npx playwright install chromium` and `npm run test:e2e` (the Playwright config starts its own preview server).

Remaining: full integrated CI, actual WebGL GPU visual review, reduced-motion and keyboard audit, representative performance measurements, and previous V3 overflow regression. Keep main and deployment separate until approval. No backend migration, database or credentials involved.


CI checkpoint: Phase-zero workflow 47564964351 on 25e707f completed successfully. Add this topic branch to the existing frontend push workflow; full frontend CI on the resulting commit remains pending. No source asset or prior landing changed.


## Ten-landing source integration — 2026-12-06
User explicitly requested merging new branches and registering new landing designs. Integrate both restoration head 951e9703 and Orbit Lab head ba0ac7a with real merge ancestry at 429fe8e. Single catalog now has ten unique concepts, including independent bilingual Orbit Lab at /lab/index.html, separate from React Orbit and green/Resonance archives. Retain canonical V3 and all nine earlier routes; lab HTML adds return-to-gallery link, assets preserved. Six generated Next alternatives and three standalone documents; illustrative preview art. Prior CI 47565446372: 30 browser passes, 3 skipped, 3 failed (two gallery traversal timeouts, V3 paused document overflow 35px). Orbit Lab CI 47565156461: 26 passed, 3 skipped, 3 failed (two React hydration errors collected during gallery/Lab navigation and same V3 overflow). Split gallery checks per route and select cards by exact href, retain existing assertions. Motion shell renders static SSR/hydration state then reads reduced-motion preference on mount; scoped decorative containment changes are candidate V3 mitigation, not verified until CI. No dependency, backend, tenant, data or manual deployment changes. Combined CI pending; source consolidation is not production certification. See [collection](landing-collection.md).

## Cinematic motion upgrade (2026-12-06)

### References and direction
- [Codrops: Cinematic 3D Scroll Experiences](https://tympanus.net/codrops/2025/11/19/how-to-build-cinematic-3d-scroll-experiences-with-gsap/) — reversible camera choreography, scroll-linked depth and lighting.
- [Codrops: The Spark](https://tympanus.net/codrops/2026/01/09/the-spark-engineering-an-immersive-story-first-web-experience/) — single story-first timeline coordinating DOM and rendering.
- [Codrops: Podium](https://tympanus.net/codrops/2026/06/23/podium-building-a-website-where-running-becomes-storytelling/) — continuous pacing and choreography.
- [MDN preserve-3d](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/transform-style), [scroll-driven timelines](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Scroll-driven_animations/Timelines) — CSS perspective and reversible progress. References for techniques only; no third-party art or source copied.

### Implementation
New `src/cinematic.js` owns the frame loop and pure `poseAt` storyboard: IGNITION (0), SEPARATE (.28), ORCHESTRATE (.58), YOUR WORLD (1). Desktop sticky sequence (205svh on eligible viewport) and regular mobile flow. The common turn/tilt/spread/zoom channels drive a five-layer CSS perspective sculpture with six solid cube faces or procedural WebGL mesh with layer twist, specular/rim lighting and camera zoom. Fallback moves even if WebGL creation fails or context is lost; static DOM remains readable without JS. Native scroll, mouse tilt, scroll progress, heading entrances, on-view reveal, scan line, pointer ring, storefront perspective/transition and animated isolation signals. Pause resets to a static pose and cancels preview animations; reduced-motion honored by default; page visibility and intersection gate rendering. No autoplay audio, no external assets, no new dependencies. Existing gallery, homepage, backend and tenant routes unchanged except a small shared MotionShell reduced-motion hydration fix: useSyncExternalStore stable SSR snapshot and live browser preference, with Lenis guarded by the preference. This is a hypothesis-based fix for React #418 on gallery, not a proven resolution until CI.

### Acceptance
Historical CI 47565156461: install, unit tests and static export passed; browser 26 passed, 3 skipped, 3 failed (Orbit Lab desktop/mobile recorded gallery React #418 and existing V3 desktop 35px overflow after pause). Phase-zero 47565156481 passed. New tests keep all existing assertions, verify storyboard clamping, forward/reverse determinism, phase boundaries, motion and pointer channels, and force WebGL unavailable to check actual changing CSS transform matrix, scroll chapters, pause/resume and overflow. Run the existing full frontend suite plus `npx playwright test e2e/orbit-lab.spec.mjs` after export. Local full checkout blocked by DNS; no claim of new runtime success until CI. GPU appearance, real device FPS and Lighthouse remain unverified. No merge/deploy. Explicit local dev URL remains /lab/index.html.

## Persian-first / sequential scroll (2026-12-06)

### Typeface and localization
Selected Vazirmatn Variable (existing pinned Fontsource 5.3.0 dependency) because it is designed for legible Persian/Arabic web UI, provides variable weights, and uses SIL OFL. References: [Fontsource font details](https://fontsource.org/fonts/vazirmatn/about), [upstream](https://github.com/rastikerdar/vazirmatn). Font preparation copies only the package's declared local WOFF2 assets, CSS and license, with no external browser request; generated directory ignored, not a tracked binary. Next config invokes preparation for dev/export and npm pretest prepares local fixtures. Source markup starts lang=fa dir=rtl and Persian content, no initial language flash; English optional toggle, direction-aware demo, translated labels. Latin brand wordmarks are intentional. Persian headings preserve connected glyphs (no letter splitting), natural spacing and variable weights. Font loading and layout tests must pass before claiming acceptance.

### Choreography
Inspired by [MDN scroll progress and view timelines](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Scroll-driven_animations/Timelines) and [Chrome scroll-driven animation guidance](https://developer.chrome.com/docs/css-ui/scroll-driven-animations). Existing 4-act dual-renderer hero plus six distinct sections: manifesto masked typography, staggered assembly cards with grid/palette/device perspective, interactive storefront, pinned horizontal gallery of three procedural brand worlds (RTL travel direction), network signal/tenant transitions and closing radial light/scale. Pure normalized scene progress and entrance progress; existing single frame controller with scroll/resize wakeups, no new animation framework. Mobile and reduced-motion/paused gallery remain normal document flow; no inaccessible hover-only controls, no new real commerce features. No external runtime assets or autoplay audio.

### Evidence and limits
Prior CI on f88a4f0: phase-zero 47569680453 succeeded, frontend 47569680433 install, unit and export succeeded; browser 30 passed, 3 skipped, 1 failed (historical V3 35px horizontal overflow on pause). All six Orbit Lab tests passed including forced CSS 3D motion; reduced-motion gallery hydration errors no longer reproduced. New source d81b67a1433a0aa038d3f60237a561eb35b0ae60 adds unit translation/font asset checks, deterministic progress tests and Playwright coverage for default Persian/RTL, actual browser font load, no-JS markup, bilingual switch and reversible sticky gallery/motion pause. New CI pending; no claim of latest runtime/visual acceptance or real GPU performance. Full local checkout unavailable in authoring sandbox. Existing homepage source and other landing designs untouched; shared Next config only prepares isolated font assets. Use npm ci, npm test and npm run build or npx next dev --hostname 127.0.0.1 --port 3006 from frontend. Open /lab/index.html. No merge or deployment.

## Visible-element timing correction (2026-12-06)

### Cause and decision
Observed source used a 12% intersection once-only reveal and section-top progress, even for elements deep in a long section. The user reported animations ending before arrival. Replace those clocks with individual stable layout-offset measurements (no transform feedback), using the actual target top relative to the unobscured viewport. Entrance starts at 76% and settles at 25% of usable height below the sticky nav; cap the final approach to available document scroll. Do not rely on a time delay after a section's first intersection. Native scroll is authoritative; forward/reverse motion scrubs the same state and pausing scroll holds the pose. Very large scroll jumps can intentionally skip intermediate poses; no wheel interception or forced waits.

### Effects
Heading and copy channels, staggered journey cards and their art, separate studio control/preview positions, network core/wires/each tenant and closing typography. Desktop horizontal gallery extends to 320svh: holds world 1 over 0–.24, world 2 over .38–.62, world 3 over .76–1, with eased strip travel between holds. Each object has its own local progress, and a future object's animation does not advance before its hold. On mobile, each world uses its own visible artwork position. Hero GPU/CSS idle clock runs only when actual visual is onscreen; hero text entry and decorative scans/marquee/signals are visibility-gated, not started for the whole page. Reduced motion and manual pause preserve static readable content. No dependency, data access, new feature or main modification.

### Verification
Prior Persian-first CI 47570986380: unit tests and static export passed; browser 34 passed, 3 skipped, 1 failed (historical V3 desktop overflow); all ten Orbit Lab browser cases passed. Phase-zero/context 47570986555 passed. New source d2d733a9c522472a6a40b036f51710bdba89bc4b adds unit boundary/stagger/dwell tests and browser checks for waiting 1.2s offscreen, no time drift at intermediate scroll, reverse transforms, visibility-gated signal loops, and object rotation while its gallery frame stays centered. Existing checks retained; mobile hero test explicitly brings the visual into frame before measuring idle motion. New acceptance pending CI. No local full checkout or new real-device/GPU/performance measurement. No merge or deployment.

## Photographic horizontal gallery (2026-12-06)

### Artwork and rights
Three original AI-generated concept still-life images were created for the fictional brand worlds and resized/encoded locally as 1440x810 WebP: `assets/form.webp` (91,200 bytes), `assets/noir.webp` (57,824 bytes), and `assets/terra.webp` (101,742 bytes). Total 250,766 bytes. No external stock/photo/CDN or live merchant products are used. Exact Git blob hashes match the optimized local files. Seven hand-authored vector icon assets (layout, palette, device, orbit, database, store, scroll) use a shared lime/dark style and are referenced in journey, architecture, and gallery. Artwork is decorative with empty alt where adjacent headings describe the concept; icons are decorative, not a substitute for accessible text. All are checked in, no remote asset runtime dependency. The storefront simulation switches its image with selected theme. Local preview serves image/webp with nosniff.

### Motion and accessibility
Desktop sticky horizontal gallery is eligible at >=860x520 and motion enabled. It retains 320svh narrative distance and three centered hold windows, with small photo perspective/zoom and local progress instead of a 185-degree rotation of the photograph. RTL/LTR direction follows document direction. On small or short viewports, the gallery becomes a native CSS scroll-snap rail; touch, trackpad and direct world selector buttons can navigate without intercepting page scroll. Horizontal overlap gates each mobile card's local motion so offscreen worlds do not animate prematurely. Buttons select the center of the corresponding desktop hold or native rail item; accessible pressed state follows current frame. No-JS and reduced/manual pause return to ordinary readable gallery layout with controls hidden. No new dependencies, tenant APIs or changes to canonical homepage. Preview MIME map adds WebP only.

### Evidence
Previous CI 47572161942: install/unit/static export passed; browser 38 passed, 3 skipped, 1 failed (existing V3 desktop overflow); all 14 Orbit Lab cases passed. Phase-zero/context 47572162046 passed. New source d019611df5f4ce55b4120cffc372316cce970160 checks three WebP RIFF headers, total byte budget and seven SVG references in unit tests; new Playwright case checks HTTP MIME, actual image decode dimensions, 960x580 desktop pinned behavior, native mobile snapping, direct tab selection centered in frame, theme image changes and pause. New CI pending; no latest browser visual, FPS or GPU claim. No manual deployment/merge. Run npm ci, npm test, npm run build and npm run test:e2e; the local dev URL remains /lab/index.html#showcase.

CI correction: frontend 47575494454 on aba596c failed the new asset-reference test (26 passed, 1 failed, build/browser skipped). Three journey icons existed but HTML replacement used mixed Persian/ASCII digits and did not insert the image tags. Source ae3091b51b2dbee65c1f09ae2e881085889fa5fc attaches all three using exact Persian digits; all seven icon references checked in source, original test retained. New CI pending.

## Combined source integration — 2026-12-06
Preserved the canonical homepage and previous gallery designs, latest Night Walk navigation, Classic static shell and Persian-first Orbit Lab. Source integration only; combined browser and context checks pending.
