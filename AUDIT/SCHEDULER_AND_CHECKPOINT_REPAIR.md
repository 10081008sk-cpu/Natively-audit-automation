# Scheduler and checkpoint repair record

Last inspected: 2026-12-16
Automation repository: `10081008sk-cpu/Natively-audit-automation`
Source repository (read-only): `10081008sk-cpu/Natively-source-code-`
Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`

## Scheduler diagnosis

- The workflow is enabled on the default branch `main`, and the repository is public, active, not archived, and not a fork.
- The workflow contains a GitHub Actions schedule of `*/5 * * * *` (best-effort, not a guaranteed five-minute SLA).
- Reviewing all 488 available recent workflow runs found five runs whose event was `schedule`. The most recent observed scheduled run was `49721806097`, created 2026-12-16 04:53:02 UTC, and completed successfully.
- The newest 100 runs did not contain a schedule event; they were mainly `workflow_dispatch` and `push`. This shows intermittent GitHub schedule delivery, but the available repository evidence does not identify an internal GitHub cause. Do not claim the cron is reliably firing every five minutes.
- The existing Google Apps Script backup was previously confirmed installed as a ten-minute time trigger. Its `triggerNativelyAudit` dispatches this workflow with `batch_size: "200"`. That explains why recent dispatched runs processed 200 files even though the workflow's declared default was 400.
- Repair: the workflow now retains the legacy dispatch input for compatibility but ignores its value and sets `BATCH_SIZE: "400"` in both the normal batch and checkpoint-retry path. Thus the existing Apps Script can continue dispatching without editing its stored script, and the controller will process up to 400 inventory paths per run.
- The preflight guard only throttles backup `workflow_dispatch` events when another run is active or a successful batch completed in the preceding nine minutes. Scheduled and push events are not suppressed.
- Workflow concurrency remains serialized with `cancel-in-progress: false`. Checkpoint-save recovery still reloads the newest `main` checkpoint and retries the bounded work up to three times.

## Latest verified inventory checkpoint\n\n- The initial full hash/inventory pass completed for all 2,922 paths at 2026-12-16 12:43:23 UTC. The following runs began a new incremental hash-revalidation pass from index 0; a cursor such as 800/2,922 is revalidation progress, not a loss of the earlier completed pass.\n- The durable `state/inventory_history.json` record preserves that completed-pass timestamp and cycle count so the master tracker can distinguish full inventory coverage from the current revalidation cursor.\n- Current semantic review status remains 1 evidence-backed AI-reviewed file and 2,921 pending review dispositions. Hash verification and static scans are not semantic file reviews.\n\n## Checkpoint and report preservation

- `state/audit_state.json` and the historical checkpoint under `state/history/` remain the authoritative resumable inventory state.
- `scripts/audit_batch.py` retains file-level audit dispositions only when both the approved source commit and SHA-256 match; changed source files lose stale review status and return to revalidation.
- The existing `electron/main.ts` review remains recorded as `AI_REVIEWED`, bound to source commit `e28476ffbeb21698f44a8eaa726e90ba803cc84d` and SHA-256 `c3464d94f08ddb733a19d178ba47cb91600896055c94e00ade1c28dc28d99de8`. Its report is `AUDIT/FILE_REVIEWS/electron_main_ts.md`.
- A deterministic queue builder now regenerates `AUDIT/REVIEW_QUEUE.csv` and `AUDIT/REVIEW_QUEUE_SUMMARY.md` from the manifest after every controller batch. A row is marked DONE only when its disposition, evidence reference, source commit, and SHA-256 all match.
- Priority routing is a path-based triage aid, not semantic review. The first generated queue contains 2,922 inventory paths: 1 completed evidence-backed review, 49 P0, 218 P1, 41 P2, and 2,613 P3 pending paths. Counts will be regenerated from the manifest after every batch.

## Remaining limitation

GitHub Actions can run static scans, inventory, format inspection, architecture heuristics, and queue/checkpoint maintenance for free. It does not provide an unattended free GPT-class semantic reviewer. The queue and per-file report structure are ready for evidence-backed reviews, but the remaining files must not be represented as line-by-line AI-reviewed merely because the scheduled workflow succeeds.

No Natively source files were changed by these repairs.
