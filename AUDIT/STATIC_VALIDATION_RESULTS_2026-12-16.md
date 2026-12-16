# Static validation results — 2026-12-16

## Run record

- First run: [Natively Source Validation #1](https://github.com/10081008sk-cpu/Natively-audit-automation/actions/runs/49804694546) (run ID `49804694546`).
- Source commit scanned: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`.
- Node artifact: `natively-node-validation-1` (artifact ID `17003464261`).
- Rust artifact: `natively-rust-dependency-audit-1` (artifact ID `17002218518`).
- CodeQL SARIF artifact: `natively-codeql-sarif-1` (artifact ID `17002913140`).
- Artifacts are retained in GitHub Actions for 30 days; this summary and triage reports are committed in the automation repository.

## Results

| Check | Result | Evidence / limitation |
|---|---|---|
| Approved source commit verification | PASS | Exact approved SHA `e28476f...` checked out read-only |
| Renderer TypeScript | PASS | `tsc --noEmit -p tsconfig.json`, exit 0 |
| Electron TypeScript | PASS | `tsc --noEmit -p electron/tsconfig.json`, exit 0 |
| ESLint baseline | NOT COMPLETED | First run passed a non-existent root `services` directory to ESLint; this is a workflow-path error, not a source lint result |
| Existing Node tests | NOT RUN | The first run stopped at the ESLint step |
| npm audit | FINDINGS | 80 full-tree vulnerable package entries: 2 critical, 17 high, 61 moderate |
| Cargo audit | FINDINGS | 24 RustSec advisories across 8 crate names, plus unmaintained/unsound/yanked warnings |
| CodeQL | PASS — TRIAGE REQUIRED | 384 source files scanned (288 TS, 86 JS, 10 HTML); 14 SARIF results manually triaged |

## Workflow correction

The validation workflow was corrected in automation commit `bc70f57ef02675a8834819140fed24474f719863`:

- ESLint scope changed to existing `electron`, `src`, and `scripts` directories.
- ESLint is run through `npx` so it does not rewrite the source `node_modules` tree or lockfile.
- ESLint and tests are allowed to run independently; recorded outcomes are enforced after artifact upload.
- `security-events: read` was added for CodeQL action metadata access. SARIF remains an artifact and is not published as alerts to the automation repository.

At the time this report was written, the corrected validation run was queued/in progress. Its ESLint and Node test results must be added after that run completes. No test pass is claimed from run #1.

## Related detailed reports

- `AUDIT/CODEQL_TRIAGE_2026-12-16.md`
- `AUDIT/DEPENDENCY_AUDIT_TRIAGE_2026-12-16.md`
- `AUDIT/FILE_REVIEWS/electron_preload_ts.md`

## Read-only guarantee

The workflow checks out the Natively source repository at the approved commit with `persist-credentials: false`. It uses `npm ci --ignore-scripts`, does not run project postinstall downloads, and does not commit to or modify the Natively source repository. No source code or dependency manifests were repaired.
