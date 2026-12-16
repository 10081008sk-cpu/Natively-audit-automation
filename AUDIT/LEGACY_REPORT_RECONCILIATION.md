# Legacy report reconciliation — 2026-12-16

## Scope and preservation

This reconciliation covers the six historical reports in `10081008sk-cpu/natively-private-work`. The original reports were read but **not edited, moved, or overwritten**. Their findings, severity labels, source citations, and line references remain intact in their original files.

- [MODULE_02A_ACTIVE_STT_PROVIDER_VERIFICATION.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_02A_ACTIVE_STT_PROVIDER_VERIFICATION.md) — report blob SHA `4b7ba06b39fd52efd3fa88fe0d7811dcd704663b`.
- [MODULE_03_SETTINGS_AND_FEATURE_WIRING_AUDIT.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_03_SETTINGS_AND_FEATURE_WIRING_AUDIT.md) — report blob SHA `738c31d94463ef84b3e6e9a1f12ec5b584e82e43`.
- [MODULE_04_WINDOW_SHORTCUT_SESSION_AUDIT.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_04_WINDOW_SHORTCUT_SESSION_AUDIT.md) — report blob SHA `af9127e4c4cca77db5cebe6c8ae98a9869724940`.
- [MODULE_04A_INDEPENDENT_EVIDENCE_VERIFICATION.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_04A_INDEPENDENT_EVIDENCE_VERIFICATION.md) — report blob SHA `40d56b4f4a08f079c0a19613d0ef998dd0ac01c2`.
- [MODULE_04B_LAZY_OVERLAY_LIFECYCLE_IMPACT.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_04B_LAZY_OVERLAY_LIFECYCLE_IMPACT.md) — report blob SHA `9ef2ec33bef0e1909809cac99f76ea1479d36bce`.
- [MODULE_04C_INDEPENDENT_REQUIREMENTS_RECONCILIATION_AND_REPAIR_READINESS.md](https://github.com/10081008sk-cpu/natively-private-work/blob/main/MODULE_04C_INDEPENDENT_REQUIREMENTS_RECONCILIATION_AND_REPAIR_READINESS.md) — report blob SHA `db46cf4ba9b077098325b5e879bcef5e644ec2d6`.

## Source snapshot reconciliation

- Approved automation source baseline: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`.
- Current source branch HEAD: `5db0175283281d6f196f5149042f0950a310e2e1`.
- GitHub compare reports the current branch is 10 commits ahead of the approved baseline; the compare result lists only five changed audit-artifact files under `AUDIT/`. No application source path appears in that compare result.
- The automation manifest is bound to `e28476ffbeb21698f44a8eaa726e90ba803cc84d` and contains 2,922 source paths. The current branch's additional commits changed audit artifacts, not application source files.

## Historical path reconciliation

- **78 distinct historical path references** were captured from the six requested reports.
- **69** resolve to paths in the current 2,922-path source manifest.
- **9** are outside the current source manifest: four dependency metadata references, two generated JavaScript references, two preload build references, and one backup glob reference. These are retained as `NEEDS_REVALIDATION`, not silently discarded. The two concrete backup source files do exist in the current manifest.
- **17** have a historical SHA-256 that exactly matches the current manifest and are marked `HISTORICAL_REVIEW_VERIFIED`.
- **61** are marked `NEEDS_REVALIDATION`: 52 current-manifest paths (51 without comparable historical hashes and one with a hash mismatch), plus 9 out-of-manifest references.
- One additional reference, `preload/index.js`, is ambiguous between `native-module/index.js` and `worker-script/node/index.js`; it is recorded separately and excluded from the 78 until its intended target is established.
- Dependency package paths under `node_modules/` are not application source. They are included as report references for the separate dependency/SBOM review.

### Hash-verified historical paths

- `electron/IntelligenceManager.ts` — `930a68f05f759d774cca2e080e34c11306a0f3620286a6682d3d83c63813f7dd`
- `electron/WindowHelper.ts` — `c115c23694071ef9f0447bba68904b84204e6529d73536df2ff7d5d091ac1356`
- `electron/WindowManager.ts` — `f94bffeabbe27a208eb1ee14d9e5fc95d34bcedfd0dac1a4f761cdd870ad84b1`
- `electron/ipcHandlers.ts` — `260cb234a9747d2f53d09827c11c87b67fb0f60df0b1fbb9042e64f478cdec17`
- `electron/main.ts` — `c3464d94f08ddb733a19d178ba47cb91600896055c94e00ade1c28dc28d99de8`
- `electron/preload.ts` — `e77b2422daa87ece21c825ba5f98d7fe0e7f2f88988e9076900fb14d20fd7d3a`
- `electron/services/KeybindManager.ts` — `f193ff2a7f254145c99171130ec25179a09467a21e32ab2f4208ebcb2297be5b`
- `electron/tsconfig.json` — `54f78e8085aeac92357d84f55217ea4f76efe90afad142935894af1d4e56415b`
- `index.html` — `ab64c967de9b1d98fd9ff3ee5f0777801e2692fdea2b0ce4365009113971adb2`
- `native-module/package-lock.json` — `fe475de1e181f686f42d2f8217213e156847ab6faec91f26e2196c29b08f5c11`
- `package-lock.json` — `bd11056f9180932f08cecb0e84e6adb2d99cec7dcc5f25281bf47873110df4c7`
- `package.json` — `3e6a5d03cc7cfa37b7034e18a4f5ab417f11b3ed0560a502213a92dfa1b36e5f`
- `renderer/package-lock.json` — `0a9291052507d6c3e3321b907582d3a9bc6854131d1ec1763f8dfd27942081b7`
- `src/App.tsx` — `1147a75578762a672a0d2e655f020d51fd92b156227fd0acd158cd37b87db3df`
- `src/components/Launcher.tsx` — `50cf2c6a766901c0719f8390a455ce4058a84693d8fb60149841369384d15147`
- `src/components/ui/TopPill.tsx` — `aba3efbe5a6d85f762b6e781dd99bbe5f64918387cf923b4c7ab49ad32a99ea5`
- `src/hooks/useShortcuts.ts` — `701dbc869671ee2519540d6b37e269865872eaeb7ceaa45e184a712cf7302dcf`

### Known hash mismatch

- `src/components/NativelyInterface.tsx`
  - Historical SHA-256: `6284922a9d2ecb9d2dfd7c11cf8994b28129f343434528098ea5e375e4d8450c`
  - Current manifest SHA-256: `24387f4d47f462ee5c319f72371a7f9e39b4d478728f8f5ea11e35c2608f3643`
  - Disposition: `NEEDS_REVALIDATION`; do not carry old line numbers forward until the current file is re-read.

### References outside the current source manifest

- `dist-electron/electron/main.js` — GENERATED_BUILD_REFERENCE
- `dist-electron/electron/WindowHelper.js` — GENERATED_BUILD_REFERENCE
- `preload/notification-preload.js` — PRELOAD_BUILD_REFERENCE
- `preload.js` — PRELOAD_BUILD_REFERENCE
- `electron/audio/whisper/whisperWorker - Backup*.ts` — BACKUP_GLOB_REFERENCE
- `node_modules/electron/package.json` — DEPENDENCY_METADATA_REFERENCE
- `node_modules/react/package.json` — DEPENDENCY_METADATA_REFERENCE
- `node_modules/typescript/package.json` — DEPENDENCY_METADATA_REFERENCE
- `node_modules/vite/package.json` — DEPENDENCY_METADATA_REFERENCE

The complete per-path mapping, source commit, current SHA-256, historical SHA-256, report names, and status are stored in `AUDIT/LEGACY_PATH_RECONCILIATION.csv`.

## Current automation/controller evidence

- The batch workflow is enabled and declares `schedule: */5 * * * *`.
- The controller enforces **400 inventory paths per run**. Run #487 completed successfully; its saved tracker records 400 hash revalidations (indices 0–400).
- GitHub Actions history for workflow ID `450202028`: 488 runs returned; 451 `workflow_dispatch`, 33 `push`, and only 4 `schedule` events. This is strong evidence that GitHub cron is not firing at the configured five-minute cadence. The event type alone cannot prove whether each dispatch was triggered by Apps Script or by a person.
- The last full inventory pass completed at `2026-12-16T13:02:06Z`. The latest saved pass is a **revalidation cycle**, not semantic-review progress: 400/2,922 (13.7%).
- Current stage counts: 1,807 static-pattern-reviewed; 1,115 binary/oversized files hash-verified and format-inspected; 869 expanded rule-based text reviews; 869 architecture maps; 2 evidence-backed semantic file reviews; 2,921 queue entries pending semantic/format/human review.
- Format-aware statuses: 600 deep-review-required, 210 metadata-only, 305 unresolved. Format inspection completion is not semantic review completion.
- Architecture extraction: 502 local import edges, 2,580 candidate cross-file call edges, 299 IPC channels, and 36 possible duplicate IPC-handler channels. These are lexical/candidate signals, not confirmed defects.
- Priority queue: P0 415, P1 134, P2 29, P3 2,343. Priority is path-based triage, not review completion.
- Final completion gate: `BLOCKED` with 5,854 blockers. The 4,491 rule matches are unverified heuristic indicators, not confirmed vulnerabilities.

## Required handling

1. Keep the six original reports untouched.
2. Carry forward only the 17 hash-matched historical dispositions as `HISTORICAL_REVIEW_VERIFIED`.
3. Re-read and revalidate the remaining 61 references before using their old line numbers or findings as current-source facts.
4. Prioritize the existing P0/P1 queue: Electron main/preload/BrowserWindow and IPC first, then audio/STT/Sherpa, filesystem/process, database/storage, and network/providers/credentials.
5. Continue storing checkpoints and reconciliation artifacts only in this automation repository. Do not modify the Natively source repository during audit.

## Additional legacy findings register

- Original source artifact: `AUDIT/SECURITY_AND_BUG_FINDINGS.md` in `10081008sk-cpu/Natively-source-code-` (blob `67913d94f2b28e9ab5d6e671133c423121eea2c3`); 32 finding/observation/update entries, preserved unchanged.
- Source-baseline comparisons for 7411883, d0d77a, 92fe937 and 411840ec to approved `e28476ffbeb21698f44a8eaa726e90ba803cc84d` show only five audit documents changed; no application source paths changed.
- Disposition: 7 baseline-backed VERIFIED* entries are `HISTORICAL_REVIEW_VERIFIED`; 3 remain `OPEN_REVIEW`; 22 are `NEEDS_REVALIDATION` because status or baseline is missing.
- Detailed line anchors and entry-by-entry mapping: `AUDIT/LEGACY_FINDINGS_RECONCILIATION.md`.
- The `premium` submodule is declared but no root gitlink is present in the approved source tree; the declared repository is inaccessible to the connected GitHub account. Premium KnowledgeOrchestrator review remains blocked.

## Additional semantic file review

- `electron/preload.ts` was fully read and cross-file traced at SHA-256 `e77b2422daa87ece21c825ba5f98d7fe0e7f2f88988e9076900fb14d20fd7d3a` (approved commit `e28476ffbeb21698f44a8eaa726e90ba803cc84d`).
- Evidence: `AUDIT/FILE_REVIEWS/electron_preload_ts.md`; disposition `AI_REVIEWED`.
- Total evidence-backed semantic file reviews: 2. This does not convert static-reviewed inventory paths into semantic reviews.
