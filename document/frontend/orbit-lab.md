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
