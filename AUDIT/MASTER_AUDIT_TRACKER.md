# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: 5db0175283281d6f196f5149042f0950a310e2e1
- Total inventory paths: 2922
- Current inventory-cycle progress: 2400 / 2922 (82.1%)
- Static-reviewed and hash-verified (cumulative status): 1486
- Blocked from text scanning and hash-verified: 914
- Pending revalidation: 522
- Not started: 0
- Last batch: 2200–2400
- Last run (UTC): 2026-12-16T04:14:09.846912+00:00
- Inventory cycle complete: False
- Heuristic indicators: 0

## Status counts

- BLOCKED_NON_UTF8: 812
- BLOCKED_OVERSIZE: 102
- PENDING_REVALIDATION: 522
- STATIC_REVIEWED: 1486

## Audit interpretation

STATIC_REVIEWED means deterministic pattern scanning only; it is not semantic review.
A carried-forward record is counted only after its current file SHA-256 matches the saved SHA-256.
PENDING_REVALIDATION records are excluded from reviewed totals until their current hashes are checked.
No file is automatically promoted to AI_REVIEWED, HUMAN_VERIFIED, or AUDITED.
Binary and oversized files are hash-verified but need format-aware review.
A completed inventory cycle does not mean the full source-code audit is complete.


## Format-aware inspection

- Blocked files in scope: 914
- Inspected in this cycle: 755 / 914
- Current batch cursor: 755 / 914
- Inspection complete: False
- This stage identifies formats and extracts limited metadata; it does not mark files AUDITED.

### Format inspection statuses

- FORMAT_IDENTIFIED_DEEP_REVIEW_REQUIRED: 429
- FORMAT_IDENTIFIED_METADATA_ONLY: 22
- FORMAT_UNRESOLVED: 304

## Incremental rule-based review

- Eligible text files: 652
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-16T04:14:10.243072+00:00
- This is expanded deterministic pattern triage, not semantic review; no file is marked AUDITED.

## Architecture evidence mapping

- Eligible text files: 652
- Mapped files: 652
- Pending files: 0
- Processed but unresolved files: 0
- Local import edges: 430
- Candidate cross-file call edges: 1893
- IPC channels observed: 299
- Possible duplicate IPC handler channels: 36
- Last batch processed: 0
- Last run (UTC): 2026-12-16T04:14:10.381363+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.
