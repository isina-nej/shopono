# Isolated Frappe Shop evaluation

Experimental single-site lab. Do not use real customer data or expose it publicly. Upstream Shop is not production-ready and requires Bench-wide server scripts. Never enable those on the shared merchant Bench for this experiment.

From repository root:

```bash
python3 infrastructure/scripts/shop-lab.py prepare
python3 infrastructure/scripts/shop-lab.py build
python3 infrastructure/scripts/shop-lab.py start
python3 infrastructure/scripts/shop-lab.py smoke
```

Open http://shop-lab.localhost:8091 (storefront), /shop (merchant), /builder (editor). Use a strong private lab password. Project shopono-shop-lab, dedicated volumes/network, unique image tag and local-only port 8091. Base Webshop configuration is unchanged. Generated workspace infrastructure/.shop-lab is ignored by Git; do not share its .env. The lab checks base source patterns and rejects changed identity or shared volumes. No automatic deletion or migration. Stop with `python3 infrastructure/scripts/shop-lab.py stop` (preserves volumes).

Before starting ensure port 8091 and project shopono-shop-lab are reserved for this lab, not an unrelated service. Local Docker administrator is trusted. Build uses existing lock plus Shop develop at fb3282081c50ad2d3d04963e8de1bf94b614547e; if upstream ref moves the build fails pending deliberate review. Compatibility and runtime remain unverified.

Evaluate using [engine assessment](../../../document/shop-engine-evaluation.md). Do not use real credentials, production payment gateways or enable ignore_csrf. Do not merge this into a public production configuration.
