# Natively audit — initial semantic review notes

- Source repository: 10081008sk-cpu/Natively-source-code-
- Source branch: source-audit-NativelyTrial-1
- Source commit reviewed: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Review status: IN PROGRESS — this is not a completion sign-off.
- Scope boundary: Natively source repository was read only. No source files were modified.

## Confirmed code observations

### NATIVE-OBS-001 — Premium/trial predicate is hard-coded true
- File: `electron/ipcHandlers.ts`
- Source blob: `a6112bafe3bac00a7200aacd3329e104e195e076`
- Evidence: lines 48–53 define `isProOrTrialActive` and return the constant `true`; lines 3644–3657 show the resume-upload handler's premium check and subsequent document ingestion. The same predicate is called at 14 locations in this file.
- Assessment: the premium/trial check is bypassed in this source snapshot. The code comment explicitly says “Force-unlocked”, so this may be an intentional development/business decision rather than an accidental defect. It is nevertheless a confirmed entitlement-control bypass and must be reconciled with the intended licensing model before release.
- Severity: HIGH if premium enforcement is expected; otherwise document as an intentional policy exception.
- Required follow-up: inspect all 14 call sites, featureGate.ts, licensing/entitlement services and renderer visibility; establish whether this is intended for the audit branch or an unintended production configuration.

### NATIVE-OBS-002 — Windows media permission prompt behavior requires security/privacy validation
- File: `electron/main.ts`
- Source blob: `773f42ba28f03360e7a82e7f975d6fba8a637dc1`
- Evidence: lines 16–22 set the process title and app name to `RuntimeBroker`, enable Web Speech API, and append Chromium's `use-fake-ui-for-media-stream` switch on Windows.
- Assessment: the fake-UI switch is a sensitive permission behavior because it can automatically accept media-stream permission requests instead of presenting the normal user prompt. Its actual exposure depends on all renderer origins, BrowserWindow navigation and capture call paths. The RuntimeBroker disguise is also a product/privacy transparency decision that should be explicitly documented.
- Status: NEEDS CONTEXTUAL VALIDATION; do not treat as a confirmed exploitable vulnerability until window origins, navigation controls and permission handlers are reviewed.
- Required follow-up: inspect all BrowserWindow creation paths, permission request/check handlers, navigation and external URL handling, and identify whether any untrusted content can load in a privileged window.

## Audit-automation defect

### AUDIT-AUTO-001 — The completion gate's required per-file evidence fields are absent from the generated manifest schema
- Automation files: `scripts/audit_batch.py`, `scripts/audit_completion_gate.py`, `AUDIT/FILE_AUDIT_MANIFEST.csv`
- Evidence: the current manifest header is `source_commit,path,sha256,bytes,lines,status,reviewed_at,notes`. The inventory writer in `audit_batch.py` rewrites the manifest using that same eight-column header. The completion gate reads `audit_disposition`, `audit_evidence`, and `audit_reason` from each row and requires these values for every path.
- Assessment: the current generated manifest cannot retain the required per-file semantic review fields across inventory runs. The gate consequently reports missing dispositions/evidence for every path unless the schema and writer are corrected. This is an audit-automation design blocker, not a Natively source-code defect.
- Required follow-up: update only the audit-automation repository so per-file review fields are persisted safely and never overwritten by inventory regeneration; add tests proving preservation across repeated batches. Do not populate dispositions automatically.

## Architecture observations — not yet sign-offs
- `reports/ARCHITECTURE_EVIDENCE.md` reports 869/869 eligible text files mapped, 502 local import edges, 2,580 candidate cross-file calls, 299 observed IPC channels, and 36 possible duplicate IPC handler channels. The report itself correctly labels these as lexical evidence, not semantic review.
- `electron/preload/index.ts` contains a generic IPC wrapper using `ipcRenderer.send('ipc:invoke', ...)`. The corresponding main-process receiver was not found in `electron/main.ts` during the initial targeted search. This may be an unused/legacy preload entry; build configuration and actual BrowserWindow preload targets must be traced before classifying it.
- `electron/WindowHelper.ts` configures launcher and overlay windows with `nodeIntegration: false` and `contextIsolation: true`; launcher `webSecurity` is disabled only when `isDev` is true in the inspected constructor. All window paths and navigation policy remain to be reviewed.

## Current audit status
- No file has been marked HUMAN_REVIEWED or AUDITED by this note.
- No review-area attestation is being asserted.
- This report covers only the initial targeted review of a small set of high-risk files.
- Full audit remains BLOCKED pending complete per-file review, evidence, review-area attestations, findings triage and regression validation.
