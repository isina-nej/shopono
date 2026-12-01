# Developer workflow and knowledge maintenance

## Before changing code
1. Read root AGENTS.md, AI context and the relevant task route.
2. Check branch and source commit; inspect relevant files and current upstream version.
3. Identify change scope, security boundaries and acceptance tests.
4. Use a topic branch; keep documentation and source changes reviewable.

## Definition of done
Source changes match requirements; tests recorded (including failures/skips); affected docs and map updated; new decisions recorded; no secret/tenant data in diff; no unexpected dependency or runtime changes; review before merge/deploy.

## Prevent knowledge drift
`project-map.json` records baseline Git blob hashes for reviewed source. The checker detects changed, missing and newly tracked files outside knowledge paths. For intentional source changes: inspect the diff, update appropriate docs and status, update source_files entries (path, responsibility, state, blob SHA via `git hash-object -- path`), and record reviewed_source_commit when available. Run checker after staging new files (Git inventory includes staged/tracked files). Do not regenerate fingerprints to silence stale docs. Review documentation ownership and status during PR review.

Map and docs are a curated semantic layer, not a full-text copy. Keep the compact context short; move detail into task-specific pages. Add a new task route when modules grow. Keep actual vs target diagrams separate.

## Handoff template
- Goal and scope
- Branch/commit and files changed
- Decisions and why
- Tests run, outcome and limitations
- Known blockers, risks and next step
- Docs updated / unresolved drift

No autonomous merge, release, migration or production destructive operation.
