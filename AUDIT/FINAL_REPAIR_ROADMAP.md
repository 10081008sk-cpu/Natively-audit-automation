# Natively audit repair roadmap

- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Current gate: BLOCKED
- Blockers: 5094

## Priority 0 — security-critical validation

- [ ] Validate docs/sherpa-stt-reconnect-investigation-report.txt docs/sherpa-stt-reconnect-investigation-report.txt:268: VAD Queue Drain Failure Due to External Buffer Error. Modify drainSegments() to call vad.front(false) and ensure vad.pop() is called in a finally block so the queue advances even when read errors occur.
- [ ] Validate docs/testing/SCREENSHOT_ANALYSIS_TEST_COVERAGE.md docs/testing/SCREENSHOT_ANALYSIS_TEST_COVERAGE.md:32: Source-Grep Test Masking Functional Path Validation. Replace source-grep assertions with direct functional unit tests importing and executing validateImagePath.
- [ ] Validate docs/testing/SCREENSHOT_ANALYSIS_TEST_COVERAGE.md docs/testing/SCREENSHOT_ANALYSIS_TEST_COVERAGE.md:104: Dynamic Action 'Answer from screen' Missing Image Path Binding. Update dynamic action acceptance handling to include captured screen image paths in the intelligence engine request.
- [ ] Validate electron/live-interview/CodeExecutor.ts electron/live-interview/CodeExecutor.ts:161: Remote Code Execution via Insecure Local Python Fallback Sandbox. Avoid using `child_process.execSync` with direct string interpolation for executing user code. If local execution is required, write the source code to a temporary file and spawn the interpreter with arguments, or restrict execution entirely to sandboxed remote engines.
- [ ] Validate electron/live-interview/CodeExecutor.ts electron/live-interview/CodeExecutor.ts:145: Insecure Sandbox Escape via Node.js vm Module. Do not execute untrusted user code in a local Node.js `vm` sandbox. Use isolated containerized runtimes (like Judge0 or Docker-based executors) for safe execution.
- [ ] Validate electron/live-interview/index.ts electron/live-interview/CodeExecutor.ts:221: Arbitrary Code Execution via Node.js vm Sandbox Fallback. Avoid using Node.js 'vm' module for executing untrusted user code. Use isolated worker threads with restricted privileges, proper sandboxing, or strictly rely on external sandboxed execution engines like Judge0.
- [ ] Validate electron/utils/curlUtils.ts electron/utils/curlUtils.ts:272: Premature Denylist Ordering in validateImagePath Blocks Legitimate macOS UserData Paths. Remove brittle root-level denylists (/Users/, /etc/, etc.) or ensure that allowed roots (userDataPath) are strictly evaluated before any general system path denylist is applied.

## Priority 1 — complete file-level evidence

- [ ] Complete remaining eligible Gemini semantic reviews for hash-verified text files.
- [ ] Resolve permanent/retryable semantic failures with documented reasons and evidence.
- [ ] Complete deep-format review for all binary, oversized and unresolved files; record parser/tool limitations.

## Priority 2 — twelve review-area assessments and sign-offs

- [ ] audio_stt_models_native_binaries: 49/80 candidate files evidence-backed; obtain independent sign-off.
- [ ] authentication_licensing_entitlements: 2/9 candidate files evidence-backed; obtain independent sign-off.
- [ ] build_test_packaging_release: 12/111 candidate files evidence-backed; obtain independent sign-off.
- [ ] cross_file_architecture_call_graph: 247/398 candidate files evidence-backed; obtain independent sign-off.
- [ ] dependencies_supply_chain: 0/21 candidate files evidence-backed; obtain independent sign-off.
- [ ] electron_main_preload_browserwindow: 32/38 candidate files evidence-backed; obtain independent sign-off.
- [ ] filesystem_path_symlink_deletion: 118/159 candidate files evidence-backed; obtain independent sign-off.
- [ ] ipc_authorization_validation: 20/20 candidate files evidence-backed; obtain independent sign-off.
- [ ] network_provider_ssrf_tls_secrets: 70/94 candidate files evidence-backed; obtain independent sign-off.
- [ ] privacy_data_retention_logging: 8/17 candidate files evidence-backed; obtain independent sign-off.
- [ ] process_execution_command_injection: 18/33 candidate files evidence-backed; obtain independent sign-off.
- [ ] regression_validation: 73/166 candidate files evidence-backed; obtain independent sign-off.

## Priority 3 — validation and final report

- [ ] Run and record relevant unit, integration, E2E, packaging and security regression tests.
- [ ] Validate all AI-reported findings and close false positives with evidence.
- [ ] Re-run the immutable source hash check and final completion gate.
- [ ] Publish a final report only when all required evidence and sign-offs pass.

This roadmap is generated from the current evidence snapshot and must be refreshed after each audit batch.
