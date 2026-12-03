# Source status and open gates

Reviewed source: `224b516146e41843f8ab2f9491e1dc95670f11da`. Phase-zero code implemented, runtime not verified. No full Shopono Docker run, DB isolation, checkout or production audit recorded. Original main remains unchanged.

| ID | Status | Evidence / remaining work |
|---|---|---|
| INF-01 | code fixed | bench set-config; live configurator gate R2 |
| INF-02 | code fixed | host wrappers and explicit operator env; live R3 |
| INF-03 | implemented, unverified | custom build, canonical manifest and app installation; R1/R3 |
| INF-04 | code fixed | official start.sh Gunicorn; R4 |
| INF-05 | mock verified | same-image nginx/assets; live R4 |
| INF-06 | code fixed | health dependencies and restart; worker/job test R4 |
| SEC-01 | mock verified | trusted local Host routing, ready marker, forged header overwrite; live R6 |
| SEC-02 | partial | root restricted, random env, distinct password from root; production secret store/rotation open |
| SEC-03 | partial | loopback only, private route guards; TLS/rate limits/authenticated isolation open |
| OPS-01 | partial | backup wrapper/runbook; off-host schedule, restore/monitoring/migration automation open |
| SAAS-01 | not implemented | commerce_platform placeholder |
| IR-01 | not implemented | commerce_iran placeholder |
| QA-01 | partial | 12 offline/mock tests passed, check.sh; CI workflow configured; execution evidence and full integration open |
| LEG-01 | not implemented | project license selection |

11 Compose definitions (9 long-running and two one-shot/profiled). Default isolated project shopono-phase-zero on port 8090. Single canonical apps manifest and checked lock; no duplicate legacy Dockerfile. No custom API or SaaS control plane. See [testing](testing.md).

## Unknowns
Local Docker/old data state, candidate image build compatibility, actual provisioned Sites, database isolation, performance, authenticated file/record access, production deployment. Do not infer completion from source.

## A3 independent public frontend
A3 branch off main adds commercial frontend prototype under frontend/. Homepage, three service journeys, growth, comparison, four fictional concepts with filtering/detail/responsive preview, local needs brief and about/contact. No actual pricing, auth, lead submission, orders, provisioning or payment. A1 is a separate branch; this does not change A1 runtime. Browser/build verification pending CI and B3 local review.

## A3 V2
Creative redesign source prepared on independent V2 branch. No production deployment or live orders. Check CI/local reports for actual build, browser and visual results.
