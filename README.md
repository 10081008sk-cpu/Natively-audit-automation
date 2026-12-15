# Natively Audit Automation

This repository runs a bounded, resumable, read-only audit pipeline against:

- Source: `10081008sk-cpu/Natively-source-code-`
- Ref: `source-audit-NativelyTrial-1`
- Source root: `natively-source/Natively Source Code/`

All checkpoints, findings, and reports are stored in this automation repository. The source checkout uses `persist-credentials: false`; no workflow step writes to the source repository.

## Review stages

1. **Inventory and legacy static scan** — records source commit, path, SHA-256, size, and a small set of deterministic indicators.
2. **Format-aware inspection** — identifies blocked/binary formats and records bounded metadata. It does not deeply audit native binaries or model files.
3. **Incremental expanded text-rule review** — runs a broader deterministic ruleset over eligible text files, recording exact file paths, line numbers, hashes, severity labels, and unverified heuristic indicators. Its separate checkpoint is `state/deep_review_state.json`; it does not overwrite the legacy checkpoint.
4. **Semgrep security scan** — runs separately on its own schedule and stores a report artifact.

A heuristic match is not a confirmed vulnerability. Every finding still needs contextual review, caller/callee tracing, and validation. None of these automated stages alone constitutes a complete semantic audit. No file is automatically marked `AUDITED`.

## Scheduling and recovery

- GitHub Actions requests the main batch every five minutes (`*/5 * * * *`); GitHub scheduled events are best-effort and may be delayed or dropped.
- The Apps Script backup trigger can dispatch the workflow when GitHub cron does not run. Its recurring execution history must be checked in the Apps Script **Executions** page; this repository cannot inspect that account-side history.
- Manual dispatch remains available from **Actions → Natively Audit Batch → Run workflow**.
- A preflight guard skips redundant manual/backup dispatches when a successful batch completed within the previous nine minutes.
- Runs are serialized with `cancel-in-progress: false`. Each successful run commits its checkpoint and reports to this automation repository and uploads a 90-day artifact.
- This is recurring batch processing, not a continuously running process or a guarantee of uninterrupted 24/7 service.

## Checkpoint preservation

The original `state/audit_state.json`, `state/format_aware_state.json`, manifests, and history files are retained. Expanded text review uses a new independent checkpoint so it can start without resetting the existing 1,807 static-reviewed records or the 850 format-aware inspections. A changed source hash causes that path to be queued again in the relevant stage.

## First setup and permissions

In this repository, open **Settings → Actions → General → Workflow permissions** and enable read/write permissions so Actions can commit checkpoints here. Keep the fine-grained token used by Apps Script scoped to this automation repository with Actions read/write permission; store it as an Apps Script Script Property named `GITHUB_TOKEN`. Never paste the token into chat or commit it to this public repository.

## Meaning of completion

A 100% inventory/hash pass is not a 100% source audit. Final completion requires every in-scope file to pass the appropriate text, format/native-binary, dependency, architecture, and cross-file review gates, with unresolved items explicitly listed. No AI provider receives source code through this pipeline.

## Evidence-based 100% completion gate

The strict completion standard is in `AUDIT/100_PERCENT_COMPLETION_STANDARD.md`. Every batch now runs `scripts/audit_completion_gate.py` and writes `AUDIT/FINAL_AUDIT_GATE.json`. The first run creates `state/audit_baseline.json` as a candidate from the checked-out source and manifest hashes; it is deliberately NOT approved automatically. A human must review and explicitly approve the fixed baseline before it can pass. Any source commit/path/hash drift blocks the gate.

The gate requires every manifest path to have an evidence-backed disposition (`HUMAN_REVIEWED`, `FORMAT_REVIEWED`, or `EXCLUDED_WITH_REASON`) and all 12 review-area attestations in `AUDIT/REVIEW_AREA_ATTESTATIONS.json`. Empty templates are intentionally blockers. Automated pattern scans, hash checks, format labels, and a green Actions run never count as semantic audit sign-off. The gate reports BLOCKED while evidence is missing; this does not stop the recurring collection batches. A PASS means the defined audit checklist is complete for that frozen snapshot, not that zero defects are guaranteed.
