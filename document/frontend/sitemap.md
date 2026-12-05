# Sitemap and status
| Path | Stage | Purpose |
|---|---|---|
| / | A3.2 | Official commercial homepage |
| /stores/ | A3.2 | Synthetic ready catalog |
| /stores/[slug]/ | A3.2 | Details |
| /demo/[slug]/ | A3.2 | Illustrative local demo, not actual tenant |
| /studio/ | A3.2 | Semi-custom service |
| /custom/ | A3.2 | Custom service |
| /services/ | A3.2 | Growth |
| /compare/ | A3.2 | Service comparison |
| /request/ | A3.2 | Local brief / recommendation |
| /about/ | A3.2 | Brand |
| /contact/ | A3.2 | Honest contact availability |
| /pricing/ | A3.4 | Approved fees and terms |
| /consultation/ | A3.4 | Real lead submission |
| /auth/, /account/, /account/stores/, /account/projects/, /account/billing/ | A3.5 | Secure customer portal |
| /cart/, /checkout/ | A3.6 | Verified payment |
| /portfolio/, /support/, /help/, /blog/, /status/, /legal/ | Later | Actual content, terms before public launch |
No links to unimplemented routes from initial navigation. No public deployment in A3.1.

## Official homepage landing collection — 2026-12-05
Source 6fc74c86217695cf8232e19fa553f70c9abf0d15 adds three alternative public homepage designs, design switcher and gallery while retaining V3 at /. See [landing collection](landing-collection.md). Static preview only; no tenant or backend changes, no new dependencies, no default selection persistence. Tests authored, execution pending. Separate branch from main; Mega reference theme remains on its own branch.

## Orbit cinematic landing — 2026-12-05
Source 2b2dc4ab2dfc860fba8858d5f8553cbb3eb03531 adds the fifth official homepage option, Orbit, with procedural React Three Fiber/WebGL layers, four scroll chapters, pointer tilt, accessible static fallback, existing conversion routes and tests. See [Orbit creative direction](orbit.md). Prior four designs and canonical V3 retained. No backend, tenant, dependencies or deployment changes; actual GPU/visual/performance acceptance remains pending.


## Nine homepage designs
| Design | Independent path |
|---|---|
| V3 Cinematic (canonical) | / |
| Launch | /landings/launch/ |
| Atelier | /landings/atelier/ |
| Command | /landings/command/ |
| Orbit | /landings/orbit/ |
| V1 Classic | /landings/classic/ |
| V2 Creative | /landings/creative/ |
| Green V4 | /landing-green/index.html |
| Resonance | /landing/index.html |
Gallery: /landings/. See [landing collection](landing-collection.md). All experimental; browser acceptance pending.


## Ten-landing source integration — 2026-12-06
User explicitly requested merging new branches and registering new landing designs. Integrate both restoration head 951e9703 and Orbit Lab head ba0ac7a with real merge ancestry at 429fe8e. Single catalog now has ten unique concepts, including independent bilingual Orbit Lab at /lab/index.html, separate from React Orbit and green/Resonance archives. Retain canonical V3 and all nine earlier routes; lab HTML adds return-to-gallery link, assets preserved. Six generated Next alternatives and three standalone documents; illustrative preview art. Prior CI 47565446372: 30 browser passes, 3 skipped, 3 failed (two gallery traversal timeouts, V3 paused document overflow 35px). Orbit Lab CI 47565156461: 26 passed, 3 skipped, 3 failed (two React hydration errors collected during gallery/Lab navigation and same V3 overflow). Split gallery checks per route and select cards by exact href, retain existing assertions. Motion shell renders static SSR/hydration state then reads reduced-motion preference on mount; scoped decorative containment changes are candidate V3 mitigation, not verified until CI. No dependency, backend, tenant, data or manual deployment changes. Combined CI pending; source consolidation is not production certification. See [collection](landing-collection.md) and [Orbit Lab](orbit-lab.md).

| Tenth design | /lab/index.html |
|---|---|

## Resonance standalone navigation
| Path | Purpose |
|---|---|
| /landing/index.html | Night Walk homepage |
| /landing/templates.html | Filterable six-concept gallery |
| /landing/features.html | Product direction and FAQ |
| /landing/about.html | Principles and development roadmap |
| /landing/start.html | Local-only store brief and existing request/contact links |
No account creation, paid plans or real tenant provisioning on these experimental pages.
