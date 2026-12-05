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
