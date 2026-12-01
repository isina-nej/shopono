# Technology and dependency inventory

| Component | Selected candidate | Evidence |
|---|---|---|
| Frappe | v16.61.0 | Git tag commit 8b19f8c8e334b48e14ecee7231a1a98774c2ebd5 |
| ERPNext | v16.61.0 | Git tag commit d770a3a62e21113b61c0c9fb932ad5ee236b74ef |
| Payments | v16.0.2 | Git tag commit b51f7a9887e1182d114598f0b8ab3ff06150ca0e |
| Webshop | version-16 | Git branch commit 5d14c61f4a771587ebdc0b6a1fec2c8921cf60bf |
| Builder | v1.40.1 | Git tag commit 1ecc0a51c50efa68fd5d5c8a2cba5d903f927d30 |
| frappe_docker | 0d38679e903d5ad416e9771f3649ca9100ffd65c | upstream custom Containerfile |
| MariaDB | mariadb:11.8 | mutable series tag |
| Redis | redis:7-alpine | mutable series tag |
| Nginx/Gunicorn | included in custom image | build/runtime not yet verified |

Verified refs 2026-12-01. Webshop declares Frappe/ERPNext v16 and required_apps payments and erpnext. Builder v1.40.1 notes a v16 asset compatibility floor 16.36.1. Version choices are plausible, not certified until image builds and tests pass.

Canonical files: infrastructure/apps.json and dependencies.lock.json. scripts/build-image.py fetches exact upstream build recipe, checks refs before and after build and tags only after checks pass. Webshop has no v16 release tag at review; if branch moves, deliberately review and update lock. Transitive packages/base image digests are not fully locked; pre/post checks are not a cryptographic proof of all resolved build inputs. Record actual image digest and bench versions after first successful build.

Licenses: Frappe MIT, ERPNext GPL-3.0, Webshop GPL-3.0, Payments MIT, Builder MIT, Press AGPL-3.0. Shopono license not selected. Review obligations before distribution. See [sources](sources.md).
