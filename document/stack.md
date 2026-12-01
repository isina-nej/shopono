# Technology and dependency inventory

Observed from baseline manifests; not a compatibility certification.

| Component | Configured value | Evidence / caveat |
|---|---|---|
| Frappe + ERPNext | frappe/erpnext:version-16 | .env.example; tag mutable |
| MariaDB | mariadb:11.8 | .env.example |
| Redis | redis:7-alpine | .env.example |
| Nginx | nginx:1.27-alpine | compose.yaml |
| Webshop | version-16 | both apps manifests; not installed by current scripts |
| Payments | version-16 | both apps manifests; not installed by current scripts |
| Builder | develop in manifests | Dockerfile uses default branch, not explicit pin |
| Custom apps | commerce_platform, commerce_iran | README placeholders only |

Relevant upstream checks made 2026-12-01: Webshop version-16 branch existed at 5d14c61f4a771587ebdc0b6a1fec2c8921cf60bf; Payments version-16 at b51f7a9887e1182d114598f0b8ab3ff06150ca0e. Their pyproject files declare Python 3.14-era requirements and Frappe v16 dependency ranges; Builder develop has an additional v16 asset-build floor noted in its manifest (16.36.1 at review time). These are moving upstream observations, not pinned build inputs.

## Dependency policy (proposed)
Use one canonical manifest, official frappe_docker custom image build, explicit compatible refs and image digests, lockfile or recorded resolution; do not install apps into live containers. Install prerequisite apps on sites in supported order (verify Webshop hooks, including Payments and ERPNext). Build assets and test migration before upgrades. Record actual image digest and app versions from bench, not just expected tags.

## Licensing
Upstream metadata at review: Frappe MIT, ERPNext GPL-3.0, Webshop GPL-3.0, Payments MIT, Builder MIT, Press AGPL-3.0. Shopono has no LICENSE at baseline. Review obligations before distribution or incorporation of Press code. Public GitHub visibility is not itself a license. See [sources](sources.md).
