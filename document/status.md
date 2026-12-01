# Source status and known gaps

Baseline: `e1027dcabe03767a3219dbb38d8fca6d70bcf4b8`. **Observed** means read from GitHub source; **verified runtime** requires a recorded command and output. No full Shopono Docker run, integration test, penetration test or benchmark is recorded by this documentation change. Historical local reports are not proof of current branch behavior.

## Observed
- 13 baseline files, 14 main commits at review; no release or custom app implementation.
- Compose contains 10 services (one configurator job + nine long-running definitions).
- Stock ERPNext image default, custom Dockerfile disconnected from Compose build configuration unless operator overrides image.
- Provisioning installs ERPNext only; Webshop, Payments, Builder are planned.
- Platform and Iran app directories contain only README files.
- No CI, test suite, backup automation or license file at baseline.

## Risk / work register
| ID | Priority | Source evidence and next action |
|---|---|---|
| INF-01 | P0 | compose.yaml configurator folded heredoc is fragile; replace with official bench set-config and test |
| INF-02 | P0 | create-tenant.sh expects exported env; make env handling explicit and secure |
| INF-03 | P0 | no integrated custom image build / app install; unify manifests, verify compatibility |
| INF-04 | P1 | backend bench serve dev server; production Gunicorn path |
| INF-05 | P1 | standalone nginx may lack app asset paths; upstream image frontend and file rules |
| INF-06 | P1 | scheduler/workers/websocket may race config; readiness and restart policies |
| SEC-01 | P0 | inbound X-Frappe-Site-Name trust and unknown hosts need controlled routing and tests |
| SEC-02 | P0 | root password in backend env; placeholder passwords and common tenant admin default; scope credentials |
| SEC-03 | P1 | no HTTPS, private file/rate-limit policy or cross-tenant acceptance tests |
| OPS-01 | P1 | no backups, restore drill, monitoring, migration orchestration |
| SAAS-01 | P0 | control plane placeholder; provisioning/domain/merchant lifecycle absent |
| IR-01 | P2 | Iran integration placeholder; no live payment or shipping contracts |
| QA-01 | P1 | no runtime automated tests/CI |
| LEG-01 | P1 | no project license selected |

P0 blocks a credible MVP or tenant safety; P1 before production; P2 follow-up after core. The register contains code findings and missing capabilities, not 14 proven exploits.

## Unknown
Current local Docker state, deployed Site list and database contents, live Vercel project access, actual image versions, performance and security guarantees. Obtain evidence before marking complete. No credentials in this document.
