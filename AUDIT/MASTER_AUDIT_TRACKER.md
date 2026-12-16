# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Hash-verified inventory coverage: 2922 / 2922
- Last full inventory pass completed (UTC): 2026-12-16T13:02:06.168651+00:00
- Current inventory pass type: REVALIDATION
- Current pass cursor: 800 / 2922 (27.4%)
- Static-reviewed and hash-verified (cumulative status): 1807
- Blocked from text scanning and hash-verified: 1115
- Pending revalidation: 0
- Not started: 0
- Last batch: 400–800
- Last run (UTC): 2026-12-16T13:09:02.115889+00:00
- Current inventory pass complete: False
- Heuristic indicators: 0
- Evidence-backed file dispositions: 1
- AI-reviewed files: 1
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

## Legacy report reconciliation — 2026-12-16

- Historical reports reconciled: 6 (Module 02A, 03, 04, 04A, 04B, 04C); originals remain unchanged in `natively-private-work`.
- Historical path references: 78; current source-manifest matches: 69; dependency/generated/backup references outside the manifest: 9.
- `HISTORICAL_REVIEW_VERIFIED`: 17 paths (exact SHA-256 match).
- `NEEDS_REVALIDATION`: 61 references, including 1 known SHA-256 mismatch and 9 references outside the current source manifest.
- Additional unresolved reference: `preload/index.js` (two possible targets; excluded from the 78 until resolved).
- Reconciliation details: `AUDIT/LEGACY_REPORT_RECONCILIATION.md`; path ledger: `AUDIT/LEGACY_PATH_RECONCILIATION.csv`.
- Original findings and line references remain preserved in the linked reports; no old report was overwritten.
- Source remains read-only. Approved baseline: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`.

## Incremental rule-based review

- Eligible text files: 869
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-16T13:09:02.511720+00:00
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
- Last run (UTC): 2026-12-16T13:09:02.678472+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.
