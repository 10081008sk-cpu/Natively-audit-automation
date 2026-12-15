# Natively Audit Automation

This repository runs a bounded, resumable **static-analysis and inventory pipeline** against the public source repository:

- Source: `10081008sk-cpu/Natively-source-code-`
- Ref: `source-audit-NativelyTrial-1`
- Source root: `natively-source/Natively Source Code/`

It never writes to the Natively source repository. It stores checkpoints and reports here.

## What it does

1. Reconciles the source tree and records the exact source commit.
2. Processes a bounded batch of files on each run, persisting file hashes and static-review status.
3. Flags heuristic indicators for human review without copying secret values into reports.
4. Preserves progress across scheduled runs and supports manual dispatch.

**Important:** `STATIC_REVIEWED` means the file was read by the deterministic scanner. It does not mean a human/AI semantic audit is complete. The worker does not trace cross-file behavior, validate exploitability, run the app, or mark files `AUDITED`. A full independent audit still requires source-level reasoning, tests and category gates.

## Schedule and controls

GitHub Actions is configured to request a run every five minutes (`*/5 * * * *`) on the default `main` branch and can also be started from **Actions → Natively Audit Batch → Run workflow**. GitHub-hosted scheduled events are best-effort: they may be delayed or dropped, so the cron expression is not a five-minute execution guarantee. Each successful batch processes up to 200 files and commits its checkpoint to this automation repository. The workflow's manual-dispatch guard does not suppress scheduled events. This is recurring batch automation, not a continuously running process or a guarantee of uninterrupted 24/7 execution.

## First setup

1. Open **Settings → Actions → General** in this repository.
2. Under Workflow permissions, select **Read and write permissions** and save. The workflow needs this to commit checkpoints to this repository only.
3. Open **Actions** and enable workflows if GitHub asks.
4. Run **Natively Audit Batch** manually once and inspect its logs/artifacts.

No AI API key is used. No secrets are required. Do not add API keys or source credentials to this public repository.

## Scope and safety

The workflow checks out the public source repository read-only. All generated state and reports are committed only to this automation repository. It does not repair, format, delete, rename, or modify application files. Review every future workflow change before enabling it.
