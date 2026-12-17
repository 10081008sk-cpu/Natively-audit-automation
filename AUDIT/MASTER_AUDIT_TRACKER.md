# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Hash-verified inventory coverage: 2922 / 2922
- Last full inventory pass completed (UTC): 2026-12-17T09:11:23.635919+00:00
- Current inventory pass type: REVALIDATION
- Current pass cursor: 1600 / 2922 (54.8%)
- Static-reviewed and hash-verified (cumulative status): 1807
- Blocked from text scanning and hash-verified: 1115
- Pending revalidation: 0
- Not started: 0
- Last batch: 1200–1600
- Last run (UTC): 2026-12-17T09:51:31.559486+00:00
- Current inventory pass complete: False
- Heuristic indicators: 0
- Evidence-backed file dispositions: 371
- AI-reviewed files: 371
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

## Historical review evidence reconciliation

- Historical reports available: 7/7
- Hash-matched historical file evidence: 10
- Hash-mismatched/stale historical evidence: 1
- NATIVELY_IMPORT_REPORT.md: NOT_FOUND_ON_HISTORICAL_MAIN
- Historical evidence is not automatically promoted to current review dispositions.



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

## Deep format inspection

- Eligible binary/oversized/unresolved files: 905
- Inspected: 905 / 905
- Pending: 0
- Inspection complete: True
- Status counts: {'DEEP_STATIC_METADATA_CAPTURED': 905}
- Static metadata only; no file is marked AUDITED or declared safe.


## Incremental rule-based review

- Eligible text files: 869
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-17T09:51:32.299962+00:00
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
- Last run (UTC): 2026-12-17T09:51:32.496567+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.


## AST architecture evidence

- Eligible JS/TS files: 376
- Parsed files: 376
- Processed: 376
- Blocked for follow-up: 0
- Pending: 0
- Stage complete: true
- Import edges: 475
- Candidate call edges: 6565
- IPC channels: 388
- Possible duplicate IPC handler channels: 36
- AST structural evidence only; not semantic review or final sign-off.

## Reconciled file-review counts

- Evidence-backed file reviews: 371
- AI-reviewed files with valid evidence: 371
- Gemini semantic reviews: 369
- Preserved historical non-Gemini AI reviews: 2
- Invalid evidence records: 0
- Semantic checkpoint completed count: 369
- Gemini review completion is not human sign-off, runtime validation, or full audit-area certification.
- Reconciliation timestamp (UTC): 2026-12-17T09:55:26.028494+00:00

## Per-file completion ledger


- STATIC_REVIEWED: 1807
- AI_REVIEWED with verified evidence: 371
- FILE_REVIEW_COMPLETE: 131
- HUMAN_VERIFIED: 0
- AUDITED: 0
- Invalid evidence records: 0
- Pending or blocked: 2551
- Per-file ledger: reports/file_completion_ledger.json
- FILE_REVIEW_COMPLETE is not equivalent to AUDITED; human validation and sign-off remain separate.

## Review-area evidence coverage

- Areas with complete candidate-file evidence: 1/12
- Areas with complete AI assessments: 0/12
- Areas signed off: 0/12
- Detailed matrix: AUDIT/REVIEW_AREA_COVERAGE.md
- Candidate membership is heuristic; this does not create sign-offs.

