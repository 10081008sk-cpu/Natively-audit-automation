# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Current inventory-cycle progress: 1400 / 2922 (47.9%)
- Static-reviewed and hash-verified (cumulative status): 1019
- Blocked from text scanning and hash-verified: 381
- Pending revalidation: 1522
- Not started: 0
- Last batch: 1200–1400
- Last run (UTC): 2026-12-16T12:02:00.785048+00:00
- Inventory cycle complete: False
- Heuristic indicators: 0

## Status counts

- BLOCKED_NON_UTF8: 335
- BLOCKED_OVERSIZE: 46
- PENDING_REVALIDATION: 1522
- STATIC_REVIEWED: 1019

## Audit interpretation

STATIC_REVIEWED means deterministic pattern scanning only; it is not semantic review.
A carried-forward record is counted only after its current file SHA-256 matches the saved SHA-256.
PENDING_REVALIDATION records are excluded from reviewed totals until their current hashes are checked.
No file is automatically promoted to AI_REVIEWED, HUMAN_VERIFIED, or AUDITED.
Binary and oversized files are hash-verified but need format-aware review.
A completed inventory cycle does not mean the full source-code audit is complete.


## Format-aware inspection

- Blocked files in scope: 381
- Inspected in this cycle: 381 / 381
- Current batch cursor: 381 / 381
- Inspection complete: True
- This stage identifies formats and extracts limited metadata; it does not mark files AUDITED.

### Format inspection statuses

- FORMAT_IDENTIFIED_DEEP_REVIEW_REQUIRED: 160
- FORMAT_IDENTIFIED_METADATA_ONLY: 22
- FORMAT_UNRESOLVED: 199

## Incremental rule-based review

- Eligible text files: 533
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-16T12:02:01.391517+00:00
- This is expanded deterministic pattern triage, not semantic review; no file is marked AUDITED.

## Architecture evidence mapping

- Eligible text files: 533
- Mapped files: 533
- Pending files: 0
- Processed but unresolved files: 0
- Local import edges: 430
- Candidate cross-file call edges: 1893
- IPC channels observed: 299
- Possible duplicate IPC handler channels: 36
- Last batch processed: 55
- Last run (UTC): 2026-12-16T12:02:01.523296+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.
