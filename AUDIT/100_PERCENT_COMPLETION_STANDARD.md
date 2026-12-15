# Natively 100% audit completion standard

## Purpose

This standard defines when the Natively source snapshot may be described as fully audited for the agreed scope. It prevents inventory progress, hash verification, format identification, or pattern scans from being presented as full audit completion.

## Immutable audit snapshot

- Repository: `10081008sk-cpu/Natively-source-code-`
- Branch: `source-audit-NativelyTrial-1`
- Source root: `natively-source/Natively Source Code/`
- Baseline commit and complete path/hash inventory: `state/audit_baseline.json`
- The baseline must be created from the checked-out source tree and then remain immutable for that audit cycle.
- Any source commit or path/hash change invalidates the affected evidence and requires a new baseline or re-review. Prior cycle reports remain preserved.

## Per-file disposition

Every path in the baseline must have exactly one explicit disposition in `AUDIT/FILE_AUDIT_MANIFEST.csv`:

- `HUMAN_REVIEWED`: source/context reviewed, with reviewer, date, scope, and evidence reference.
- `FORMAT_REVIEWED`: non-source/binary/generated asset examined with a suitable format-specific method and evidence.
- `EXCLUDED_WITH_REASON`: demonstrably outside the agreed audit scope, with a specific reason and approval evidence.

A SHA-256 match, extension classification, metadata extraction, regex scan, or successful CI job is not a qualifying disposition. Missing, stale, ambiguous, or unsupported entries remain blockers.

## Required review areas

The final gate requires evidence-based sign-off for each applicable area:

1. Electron main process, BrowserWindow lifecycle, navigation, webPreferences, preload and context isolation.
2. IPC: sender/frame authorization, channel inventory, payload validation, duplicate registration, privilege boundaries.
3. Filesystem: path canonicalization, traversal, symlink handling, deletion, import/export, local preview and file URL access.
4. Process execution: shell/curl/execa/spawn, argument construction, environment inheritance and command injection.
5. Network/provider layer: URL validation, SSRF, TLS, redirects, secrets, retries, logging and data retention.
6. Authentication, licensing, premium/entitlement enforcement and trust boundaries.
7. Audio/STT/model lifecycle, native bindings, Rust/Node binaries, worker threads and model loading.
8. Dependency and supply-chain review: direct/transitive dependencies, lockfiles, scripts, licenses and known advisories.
9. Cross-file architecture: entry points, callers/callees, event flows, state ownership and lifecycle cleanup.
10. Build, test, packaging, update and release pipeline.
11. Privacy and data handling: credentials, logs, transcripts, screenshots, temporary files and deletion.
12. Regression validation: relevant unit/integration/build/security checks and documented limitations.

For each area, record reviewer, date, evidence paths/line ranges, tools/commands, outcome, and unresolved items in `AUDIT/REVIEW_AREA_ATTESTATIONS.json`.

## Findings policy

Every heuristic indicator must be triaged as confirmed, false positive with rationale, duplicate with canonical finding reference, or unresolved. Unresolved critical/high findings block sign-off. A clean scanner output is not proof of absence of vulnerabilities.

## Final completion gate

The gate may report `PASS` only when all of the following hold:

- The live source tree exactly matches the approved baseline path set and hashes.
- The manifest accounts for every baseline path exactly once.
- Every path has an acceptable disposition and evidence.
- All required review areas have complete, evidence-backed sign-offs.
- Dependencies and cross-file relationships have been assessed.
- All findings are triaged; no unresolved critical/high finding remains.
- Required tests/build/security validations have recorded outcomes.
- The final reports agree on source commit, inventory size, findings and limitations.

Otherwise it reports `BLOCKED` and lists the exact missing evidence. A 100% file-accounting result is a coverage statement, not a guarantee of zero defects. No process can honestly guarantee that software contains no bugs or vulnerabilities.

## Change control

Do not edit the Natively source repository during this audit. Changes to this automation repository must preserve prior checkpoints and reports. Never send source code to external AI services without explicit user approval. Feature development should begin only after the gate passes or the user explicitly accepts a documented residual-risk exception.
