# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Hash-verified inventory coverage: 2922 / 2922
- Last full inventory pass completed (UTC): 2026-12-16T13:21:05.096721+00:00
- Current inventory pass type: REVALIDATION
- Current pass cursor: 1200 / 2922 (41.1%)
- Static-reviewed and hash-verified (cumulative status): 1807
- Blocked from text scanning and hash-verified: 1115
- Pending revalidation: 0
- Not started: 0
- Last batch: 800–1200
- Last run (UTC): 2026-12-16T13:29:11.056476+00:00
- Current inventory pass complete: False
- Heuristic indicators: 0
- Evidence-backed file dispositions: 2
- AI-reviewed files: 2
- Human-reviewed files: 0
- Format-reviewed files: 0

## Status counts

- BLOCKED_NON_UTF8: 1001
- BLOCKED_OVERSIZE: 114
- STATIC_REVIEWED: 1807

## Audit interpretation

STATIC_REVIEWED means deterministic pattern scanning only; it is not semantic review.
A carried-forward record is counted only after its current file SHA-256 matches the saved SHA-256.
PENDING_REVALIDATION records are excluded from reviewed totals until their current hashes are checked.
No file is automatically promoted to AI_REVIEWED, HUMAN_VERIFIED, or AUDITED.
Binary and oversized files are hash-verified but need format-aware review.
A completed inventory cycle does not mean the full source-code audit is complete.


## Format-aware inspection

- Blocked files in scope: 1115
- Inspected in this cycle: 1115 / 1115
- Current batch cursor: 1115 / 1115
- Inspection complete: True
- This stage identifies formats and extracts limited metadata; it does not mark files AUDITED.

### Format inspection statuses

- FORMAT_IDENTIFIED_DEEP_REVIEW_REQUIRED: 600
- FORMAT_IDENTIFIED_METADATA_ONLY: 210
- FORMAT_UNRESOLVED: 305


## Semantic review checkpoint — electron/preload.ts — 2026-12-16

- `electron/preload.ts` has been fully read (1,538 lines) and bound to SHA-256 `e77b2422daa87ece21c825ba5f98d7fe0e7f2f88988e9076900fb14d20fd7d3a` at approved commit `e28476ffbeb21698f44a8eaa726e90ba803cc84d`.
- Evidence report: `AUDIT/FILE_REVIEWS/electron_preload_ts.md`; manifest disposition: `AI_REVIEWED`.
- Semantic file reviews now: 2 (`electron/main.ts`, `electron/preload.ts`). This is distinct from 1,807 static-pattern-reviewed paths and 17 hash-matched historical report references.
- Added evidence ledger entries: PRELOAD-001 (stale credential response type), PRELOAD-002 (dormant SafeIPC protocol mismatch), CODE-001 (conditional CodeExecutor shell execution risk).
- Open follow-ups: unresolved preload channels; per-window capability scope; premium KnowledgeOrchestrator submodule unavailable; active IPC sender/frame authorization remains MAIN-001.
- No Natively source files changed.

## Incremental rule-based review

- Eligible text files: 869
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-16T13:29:11.601715+00:00
- This is expanded deterministic pattern triage, not semantic review; no file is marked AUDITED.

## Architecture evidence mapping

- Eligible text files: 869
- Mapped files: 869
- Pending files: 0
- Processed but unresolved files: 0
- Local import edges: 502
- Candidate cross-file call edges: 2580
- IPC channels observed: 299
- Possible duplicate IPC handler channels: 36
- Last batch processed: 0
- Last run (UTC): 2026-12-16T13:29:11.742473+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.
