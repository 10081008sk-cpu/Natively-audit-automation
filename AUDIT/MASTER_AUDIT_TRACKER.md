# Natively source-code audit — master tracker

- Source repository: 10081008sk-cpu/Natively-source-code-
- Branch: source-audit-NativelyTrial-1
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Total inventory paths: 2922
- Hash-verified inventory coverage: 2922 / 2922
- Last full inventory pass completed (UTC): 2026-12-16T13:34:26.180850+00:00
- Current inventory pass type: COMPLETE
- Current pass cursor: 2922 / 2922 (100.0%)
- Static-reviewed and hash-verified (cumulative status): 1807
- Blocked from text scanning and hash-verified: 1115
- Pending revalidation: 0
- Not started: 0
- Last batch: 2800–2922
- Last run (UTC): 2026-12-16T13:34:26.180850+00:00
- Current inventory pass complete: True
- Heuristic indicators (unverified, cumulative): 4,491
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

## Incremental rule-based review

- Eligible text files: 869
- Reviewed by version 1 ruleset: 869
- Pending in this stage: 0
- Heuristic indicators (unverified): 4491
- Last batch processed: 0
- Last run (UTC): 2026-12-16T13:34:26.798706+00:00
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
- Last run (UTC): 2026-12-16T13:34:26.940871+00:00
- This is lexical evidence extraction, not semantic audit or file-level sign-off.

## P0/P1 call-path review checkpoint — 2026-12-16

- `AUDIT/IPC_CHANNEL_MAP.md` maps 269 unique `safeHandle` registrations, 250 unique preload invoke channels, 35 handler-only channels, and 5 unresolved preload-only channels. This is lexical mapping, not semantic sign-off.
- `electron/ipcHandlers.ts` (4,702 lines) is `REVIEW_IN_PROGRESS`; selected high-risk ranges have been traced. Its manifest row remains `STATIC_REVIEWED` until the entire file and all callers/callees are reviewed.
- Partial evidence: `AUDIT/FILE_REVIEWS/electron_ipcHandlers_ts.partial.md`.
- Custom-provider network call path: `AUDIT/FILE_REVIEWS/LLMHelper_custom_provider_path.md`.
- New findings added to the evidence ledger: NET-004 (P1 active custom-provider SSRF gap), NET-005 (P2 conditional Curl-provider SSRF bypass), FS-001 (P1 Local Whisper model-delete path traversal), FS-002 (P1 screenshot deletion is not restricted to screenshot-owned paths), and STT-010 (P2 unvalidated remote Local Whisper model ID).
- Existing findings retained: MAIN-001, MAIN-002, MAIN-007, SEC-002, OBS-001, INT-001, and CODE-001. No source repair was performed.
- Current priority: finish `ipcHandlers.ts` end-to-end, then continue Electron filesystem/process/network handlers, credentials, audio/STT, and provider call paths.

