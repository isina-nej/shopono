# Shopono agent instructions

Start with [document/README.md](document/README.md) and [document/AI-CONTEXT.md](document/AI-CONTEXT.md). Read only the task-specific documents listed in the index or machine-readable [project map](document/project-map.json). Inspect relevant source before editing; documentation is not a substitute for checking implementation.

- Shopono is a self-hostable SaaS store builder, not a marketplace. Keep a shared application codebase and a database per Frappe Site.
- Treat the control plane and tenant stores as separate trust boundaries. Never expose DB root credentials, private files, tokens, backups, or real tenant data. Do not mount the Docker socket in a public application.
- Current repository is infrastructure scaffolding, not a functioning SaaS product. Do not invent implemented endpoints, DocTypes, tests, or working deployments.
- Prefer upstream Frappe/ERPNext and frappe_docker patterns; do not edit upstream core unless explicitly justified. Pin and test compatible dependencies.
- For infrastructure changes read [architecture](document/architecture.md), [operations](document/operations.md), and [security](document/security.md). For new features read [product](document/product.md), [contracts](document/contracts.md), and [roadmap](document/roadmap.md).
- Work in a topic branch, never merge or deploy without explicit approval. Avoid destructive commands against real sites, volumes, and databases.
- Run `python3 document/tools/context.py --check` from repository root. See [testing](document/testing.md) for runtime checks; report tests actually run and limitations.
- Update the relevant documents, project map (including source fingerprints), decisions, and status in the same PR as source changes. Do not refresh fingerprints until the changed sources have been reviewed.
- If source contradicts documentation, inspect source and update documentation; distinguish observed source, verified runtime behavior, proposed design and unknowns.

Read [contributing](document/contributing.md) for definition of done and handoff.
