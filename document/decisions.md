# Architecture decision records

Status: lightweight MADR-inspired records. Observed direction is inferred from baseline and product goal; proposed records require maintainer approval before major implementation.

## ADR-001 — shared Bench and database per Site
Status: observed direction. Context: merchant data independence with one maintainable codebase. Decision: use Frappe Site boundary rather than shared table tenant_id or per-merchant fork. Consequences: easier schema separation and backup; shared resource contention remains; test isolation.

## ADR-002 — separate platform and merchant data
Status: proposed, consistent with infrastructure README. Decision: central platform Site holds tenant metadata; tenant commerce records stay in tenant Sites. Alternatives: central DB containing all orders, or fully independent systems. Consequences: need audited cross-site support and privileged provisioner; avoid global DB credentials in public code.

## ADR-003 — upstream custom-image pattern
Status: proposed. Decision: use official frappe_docker build and pinned app refs; prefer upstream conventions over manual live installs. Consequences: reproducibility and upgrades improve, initial compatibility testing required.

## ADR-004 — lean control plane informed by Press
Status: proposed. Decision: study Press patterns rather than install all Press by default. Alternatives: full Press deployment, greenfield orchestration. Consequences: smaller MVP, but implement lifecycle safeguards; AGPL obligations require review if copying code.

## ADR-005 — docs-as-code and progressive context
Status: implemented by this documentation change, pending merge. Decision: Markdown in document/, root AGENTS.md, task routes, machine map and freshness checks; optional external tooling. Alternatives: giant prompt, external wiki, vector DB first. Consequences: portable, no paid dependency, requires doc updates alongside code.

## ADR template
Title / status (proposed, accepted, superseded) / date / context / decision / considered alternatives / consequences / validation / supersedes or links. Never rewrite historical rationale silently.

## ADR-006 — isolate phase-zero development stack
Status: implemented in development branch, runtime unverified. Decision: fresh Compose project shopono-phase-zero, loopback port 8090, no automatic old-volume adoption; privileged manual provisioning service, ready marker, shared baked image, strict local host routing. Consequences: old environment remains separate; custom domains/TLS require future design. Candidate upstream refs checked before/after build; no fully immutable transitive lock yet. Acceptance R1–R6 in testing.md.

## A3 ADR — independent commercial frontend
Static Next.js prototype on a branch off main, no backend credentials and no live orders. Separate business operations Site later; retain Frappe-only control plane and tenant boundaries. See [architecture](frontend/architecture.md).
