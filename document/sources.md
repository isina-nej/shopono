# Reference library and tooling research

Reviewed 2026-12-01. These are starting points for targeted verification; not a claim that every upstream page has been read.

## Upstream authoritative sources
- [Frappe Sites](https://docs.frappe.io/framework/user/en/basics/sites): Site tenancy.
- [Frappe architecture](https://docs.frappe.io/framework/user/en/basics/architecture): framework components.
- [Frappe v16 source](https://github.com/frappe/frappe/tree/version-16): request handling and Bench commands.
- [ERPNext](https://github.com/frappe/erpnext): ERP domain.
- [Frappe Docker Compose](https://github.com/frappe/frappe_docker/blob/main/compose.yaml): official container baseline.
- [Custom image build](https://github.com/frappe/frappe_docker/blob/main/docs/02-setup/02-build-setup.md): app build pattern.
- [Webshop v16](https://github.com/frappe/webshop/tree/version-16), [Payments v16](https://github.com/frappe/payments/tree/version-16), [Builder](https://github.com/frappe/builder): dependency manifests and integration.
- [Press](https://github.com/frappe/press): SaaS infrastructure reference, not installed.
- [Docker Compose](https://docs.docker.com/compose/): environment, dependencies and validation.

## Knowledge tooling selection
| Technique | Source | Shopono decision |
|---|---|---|
| AGENTS.md | [standard](https://agents.md/) | canonical root instructions |
| llms.txt | [proposal](https://llmstxt.org/) | repository-local curated index, not automatic ingestion guarantee |
| Diátaxis | [framework](https://diataxis.fr/) | separate orientation, how-to, reference, explanations |
| C4 | [model](https://c4model.com/) | context/container diagrams; defer unnecessary code-level views |
| arc42 | [template](https://arc42.org/overview/) | lightweight architecture and quality constraints |
| MADR | [ADR format](https://adr.github.io/madr/) | decision log |
| Mermaid | [documentation](https://mermaid.js.org/) | diagrams as text |
| Repomix | [configuration](https://repomix.com/guide/configuration) | optional compressed source export; not required |
| Aider repository map | [documentation](https://aider.chat/docs/repomap.html) | optional task-oriented symbol map as Python/JS grows |
| Copilot instructions | [official docs](https://docs.github.com/en/copilot/reference/custom-instructions-support) | adapter to canonical instructions |
| MCP | [protocol](https://modelcontextprotocol.io/) | optional read-only resource interface later; not installed |
| MkDocs | [documentation](https://www.mkdocs.org/) | optional browsable docs site later; not required |

## Optional Repomix
Run only if a broader code snapshot is necessary. Review the project config and use an explicit installed version of Repomix:
```bash
repomix --config document/repomix.config.json --output /tmp/shopono-repomix.md
```
The config is a starting point, not a security guarantee. Keep Secretlint enabled, avoid real site data, inspect output before sharing. No tool needs access to customer data or credentials. Prefer the smaller built-in context pack for initial onboarding. Do not commit generated dumps.

## Phase-zero upstream review
- [Pinned custom Containerfile](https://github.com/frappe/frappe_docker/blob/0d38679e903d5ad416e9771f3649ca9100ffd65c/images/custom/Containerfile)
- [Pinned nginx template](https://github.com/frappe/frappe_docker/blob/0d38679e903d5ad416e9771f3649ca9100ffd65c/resources/core/nginx/nginx-template.conf)
- [Frappe v16.61.0 Site commands](https://github.com/frappe/frappe/blob/v16.61.0/frappe/commands/site.py)
- [Webshop v16 hooks](https://github.com/frappe/webshop/blob/version-16/webshop/hooks.py)
Candidate refs and limitations recorded in infrastructure/dependencies.lock.json.
