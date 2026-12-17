# Natively Developer Knowledge Base

This directory is the durable, source-commit-bound reference for future feature development, refactoring, and code removal. It is stored in the audit automation repository, not in the read-only Natively source repository.

## Start here

1. Confirm the proposed work targets the approved source commit shown in `FILE_INDEX.csv`. If the source branch/commit changes, regenerate and re-review affected records before relying on old evidence.
2. Search `FILE_INDEX.csv` for the feature's likely files, related services, IPC channels, tests, and native modules.
3. Open each linked per-file review in `../AUDIT/FILE_REVIEWS/`. The review is the detailed evidence; the index is only a navigation/catalog layer.
4. Check `../reports/architecture_evidence.json`, `../reports/ast_architecture.json`, and the architecture/IPC reports when present. These are candidate edges and must retain their VERIFIED/INFERRED distinction.
5. Read `FEATURE_CHANGE_IMPACT_TEMPLATE.md` and complete it before implementation or removal.

## What is recorded

- A row for every inventoried source path, including files not yet semantically reviewed.
- Exact approved source commit and SHA-256 from the manifest/ledger.
- Static disposition, semantic evidence disposition, file-completion status, and audit status as separate fields.
- A link to the detailed per-file evidence when it exists.
- Explicit pending/blocked reasons instead of silently omitting files.

Detailed per-file review reports preserve responsibilities, execution flows, findings, positive controls, dependencies/callers, line evidence, unresolved questions, and validation not run. Binary, media, model, and oversized files need format-appropriate inspection; a metadata-only record is not a semantic source review.

## Important status meanings

- `STATIC_REVIEWED`: deterministic static scanning only.
- `AI_REVIEWED`: hash-bound AI review evidence exists; it is not independent human sign-off.
- `FILE_REVIEW_COMPLETE`: configured file-level evidence coverage is complete; it is not the same as `AUDITED`.
- `HUMAN_VERIFIED`: independent human verification evidence exists.
- `AUDITED`: all required evidence and sign-off gates passed.

Never describe pending, blocked, inferred, metadata-only, or untested items as verified or safe.

## Feature addition workflow

- Trace the feature from UI/renderer through preload/API boundary, IPC handler, main-process/service layer, persistence/network/native provider, and tests as applicable.
- Identify existing ownership and lifecycle before adding another manager, listener, timer, IPC channel, or provider.
- Reuse existing abstractions where appropriate; do not duplicate a capability without explaining why.
- Define behavior, failure states, permission boundaries, data retention, performance budget, and compatibility.
- Add/update unit, integration, end-to-end, security, and packaging tests appropriate to the change.
- Update the relevant file reviews and architecture evidence after the source commit changes.

## Code/file removal workflow

Do not delete code based only on a search result or an AI suggestion. First:
- Search all imports, exports, dynamic imports, string-based module loads, IPC channel names, event names, command invocations, config references, build scripts, packaging rules, tests, docs, and plugin/provider registries.
- Trace callers and lifecycle/cleanup paths, including error and shutdown paths.
- Check public APIs, persisted settings/data migrations, backwards compatibility, feature flags, user data, and external integrations.
- Confirm replacement behavior and add regression tests.
- Remove in a separate, reviewable source change; run typecheck, lint, unit/integration/E2E tests, packaging, and security checks.
- Regenerate the index and mark old evidence stale when the file hash or source commit changes.

## Evidence limitations

The knowledge base is an aid to engineering decisions, not a guarantee that every relationship has been found. Static/AST call edges can be incomplete, dynamic behavior may not be discoverable, and source review does not prove runtime behavior. Verify all critical paths in code and tests before changing them.
