# Natively audit repair roadmap

- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Current gate: BLOCKED
- Blockers: 5508

## Priority 0 — security-critical validation

- [ ] Validate electron/live-interview/CodeExecutor.ts electron/live-interview/CodeExecutor.ts:161: Remote Code Execution via Insecure Local Python Fallback Sandbox. Avoid using `child_process.execSync` with direct string interpolation for executing user code. If local execution is required, write the source code to a temporary file and spawn the interpreter with arguments, or restrict execution entirely to sandboxed remote engines.
- [ ] Validate electron/live-interview/CodeExecutor.ts electron/live-interview/CodeExecutor.ts:145: Insecure Sandbox Escape via Node.js vm Module. Do not execute untrusted user code in a local Node.js `vm` sandbox. Use isolated containerized runtimes (like Judge0 or Docker-based executors) for safe execution.
- [ ] Validate electron/live-interview/index.ts electron/live-interview/CodeExecutor.ts:221: Arbitrary Code Execution via Node.js vm Sandbox Fallback. Avoid using Node.js 'vm' module for executing untrusted user code. Use isolated worker threads with restricted privileges, proper sandboxing, or strictly rely on external sandboxed execution engines like Judge0.

## Priority 1 — complete file-level evidence

- [ ] Complete remaining eligible Gemini semantic reviews for hash-verified text files.
- [ ] Resolve permanent/retryable semantic failures with documented reasons and evidence.
- [ ] Complete deep-format review for all binary, oversized and unresolved files; record parser/tool limitations.

## Priority 2 — twelve review-area assessments and sign-offs

- [ ] audio_stt_models_native_binaries: 41/80 candidate files evidence-backed; obtain independent sign-off.
- [ ] authentication_licensing_entitlements: 1/9 candidate files evidence-backed; obtain independent sign-off.
- [ ] build_test_packaging_release: 0/2256 candidate files evidence-backed; obtain independent sign-off.
- [ ] cross_file_architecture_call_graph: 173/398 candidate files evidence-backed; obtain independent sign-off.
- [ ] dependencies_supply_chain: 0/21 candidate files evidence-backed; obtain independent sign-off.
- [ ] electron_main_preload_browserwindow: 21/38 candidate files evidence-backed; obtain independent sign-off.
- [ ] filesystem_path_symlink_deletion: 71/163 candidate files evidence-backed; obtain independent sign-off.
- [ ] ipc_authorization_validation: 16/20 candidate files evidence-backed; obtain independent sign-off.
- [ ] network_provider_ssrf_tls_secrets: 58/135 candidate files evidence-backed; obtain independent sign-off.
- [ ] privacy_data_retention_logging: 6/23 candidate files evidence-backed; obtain independent sign-off.
- [ ] process_execution_command_injection: 14/35 candidate files evidence-backed; obtain independent sign-off.
- [ ] regression_validation: 51/166 candidate files evidence-backed; obtain independent sign-off.

## Priority 3 — validation and final report

- [ ] Run and record relevant unit, integration, E2E, packaging and security regression tests.
- [ ] Validate all AI-reported findings and close false positives with evidence.
- [ ] Re-run the immutable source hash check and final completion gate.
- [ ] Publish a final report only when all required evidence and sign-offs pass.

This roadmap is generated from the current evidence snapshot and must be refreshed after each audit batch.
