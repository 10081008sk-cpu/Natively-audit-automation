# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Current inventory-cycle progress: 2600 / 2922 (89.0%)
- Static-reviewed and hash-verified (cumulative status): 1660
- Blocked from text scanning and hash-verified: 940
- Pending revalidation: 322
- Not started: 0
- Last batch: 2200–2600
- Last run (UTC): 2026-12-16T12:14:06.817735+00:00
- Inventory cycle complete: False
- Heuristic indicators: 0
- Evidence-backed file dispositions: 0
- AI-reviewed files: 0
- Human-reviewed files: 0
- Format-reviewed files: 0

## Status counts

- BLOCKED_NON_UTF8: 827
- BLOCKED_OVERSIZE: 113
- PENDING_REVALIDATION: 322
- STATIC_REVIEWED: 1660

## Audit interpretation

STATIC_REVIEWED means deterministic pattern scanning only; it is not semantic review.
A carried-forward record is counted only after its current file SHA-256 matches the saved SHA-256.
PENDING_REVALIDATION records are excluded from reviewed totals until their current hashes are checked.
No file is automatically promoted to AI_REVIEWED, HUMAN_VERIFIED, or AUDITED.
Binary and oversized files are hash-verified but need format-aware review.
A completed inventory cycle does not mean the full source-code audit is complete.


## Format-aware inspection

- Blocked files in scope: 940
- Inspected in this cycle: 728 / 940
- Current batch cursor: 728 / 940
- Inspection complete: False
- This stage identifies formats and extracts limited metadata; it does not mark files AUDITED.

### Format inspection statuses

- FORMAT_IDENTIFIED_DEEP_REVIEW_REQUIRED: 402
- FORMAT_IDENTIFIED_METADATA_ONLY: 22
- FORMAT_UNRESOLVED: 304

## Incremental rule-based review

- Eligible text files: 733
- Reviewed by version 1 ruleset: 733
- Pending in this stage: 0
- Heuristic indicators (unverified): 4381
- Last batch processed: 0
- Last run (UTC): 2026-12-16T12:14:07.244169+00:00
- This is expanded deterministic pattern triage, not semantic review; no file is marked AUDITED.

## Architecture evidence mapping

- Eligible text files: 733
- Mapped files: 733
- Pending files: 0
- Processed but unresolved files: 0
- Local import edges: 455
- Candidate cross-file call edges: 2197
- IPC channels observed: 299
- Possible duplicate IPC handler channels: 36
- Last batch processed: 81
- Last run (UTC): 2026-12-16T12:14:09.327039+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.
