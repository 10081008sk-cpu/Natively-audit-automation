# Natively source-code audit report

**Status: PROVISIONAL — AUDIT BLOCKED**

- Generated (UTC): 2026-12-16T21:34:28.572413+00:00
- Source repository: 10081008sk-cpu/Natively-source-code-
- Source branch: source-audit-NativelyTrial-1
- Approved source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Source repository modified: No
- Evidence-based final gate: BLOCKED
- Remaining gate blockers: 5490

## Inventory and review counts

- Inventory paths: 2922
- Gemini successful semantic reviews: 181
- Evidence-backed AI file reviews: 183
- Human-reviewed files: 0
- Format-reviewed files: 0
- Parsed AI review documents: 181
- AI-reported findings (unverified): 101
- Static heuristic indicators (unverified): 4491

### Manifest inventory status

- BLOCKED_NON_UTF8: 1001
- BLOCKED_OVERSIZE: 114
- STATIC_REVIEWED: 1807

### Audit dispositions

- AI_REVIEWED: 183
- PENDING: 2739

## Binary and oversized-file inspection

- Format-aware inspected: 1115/1115
- Deep-format inspected: 300/905
- Deep-format pending: 605

## Architecture evidence

- Lexically mapped text files: 869
- AST-parsed JS/TS files: 376/376
- AST files pending: 0

## Historical module evidence

- Historical module reports available: 7/7
- Historical per-file hashes matching current source: 10
- Historical per-file hashes stale/mismatched: 1
- NATIVELY_IMPORT_REPORT.md: NOT_FOUND_ON_HISTORICAL_MAIN
- Historical matches are not counted as current AI reviews or sign-offs.

## Twelve security and architecture review areas

| Area | Candidate files | Evidence-backed | Pending | Coverage | Sign-off |
|---|---:|---:|---:|---:|---|
| audio_stt_models_native_binaries | 80 | 42 | 38 | 52.5% | PENDING | NOT SIGNED |
| authentication_licensing_entitlements | 9 | 2 | 7 | 22.22% | PENDING | NOT SIGNED |
| build_test_packaging_release | 111 | 0 | 111 | 0.0% | PENDING | NOT SIGNED |
| cross_file_architecture_call_graph | 398 | 182 | 216 | 45.73% | PENDING | NOT SIGNED |
| dependencies_supply_chain | 21 | 0 | 21 | 0.0% | PENDING | NOT SIGNED |
| electron_main_preload_browserwindow | 38 | 22 | 16 | 57.89% | PENDING | NOT SIGNED |
| filesystem_path_symlink_deletion | 159 | 80 | 79 | 50.31% | PENDING | NOT SIGNED |
| ipc_authorization_validation | 20 | 17 | 3 | 85.0% | PENDING | NOT SIGNED |
| network_provider_ssrf_tls_secrets | 94 | 60 | 34 | 63.83% | PENDING | NOT SIGNED |
| privacy_data_retention_logging | 17 | 8 | 9 | 47.06% | PENDING | NOT SIGNED |
| process_execution_command_injection | 33 | 14 | 19 | 42.42% | PENDING | NOT SIGNED |
| regression_validation | 166 | 59 | 107 | 35.54% | PENDING | NOT SIGNED |

## AI-reported findings requiring validation

- **CRITICAL** electron/live-interview/CodeExecutor.ts — Remote Code Execution via Insecure Local Python Fallback Sandbox (electron/live-interview/CodeExecutor.ts:161).
- **HIGH** electron/live-interview/CodeExecutor.ts — Insecure Sandbox Escape via Node.js vm Module (electron/live-interview/CodeExecutor.ts:145).
- **HIGH** electron/live-interview/index.ts — Arbitrary Code Execution via Node.js vm Sandbox Fallback (electron/live-interview/CodeExecutor.ts:221).
- **MEDIUM** electron/EnterpriseArchitecture.ts — Massive Code Duplication in IPC Handlers (wireIntegration) (electron/EnterpriseArchitecture.ts:245-560).
- **MEDIUM** electron/ScreenshotHelper.ts — Potential Shell Injection Vector in Linux Screenshot Fallbacks via Unsanitized Shell Operators (electron/ScreenshotHelper.ts:499).
- **MEDIUM** electron/audio/LocalWhisperSTT - backup2.ts — Command Injection Risk via Unescaped Process ID in Taskkill (electron/audio/LocalWhisperSTT - backup2.ts:80).
- **MEDIUM** electron/audio/LocalWhisperSTT.ts — Unhandled SettingsManager Require Failure (electron/audio/LocalWhisperSTT.ts:133).
- **MEDIUM** electron/audio/SherpaSTT.ts — Upstream VAD Buffer Incompatibility Risks Silent Failure (src/main/services/SherpaAutoService.ts:268).
- **MEDIUM** electron/audio/whisper/whisperWorker -  backup3.ts — Use of `new Function` for Dynamic Import (electron/audio/whisper/whisperWorker -  backup3.ts:13).
- **MEDIUM** electron/audio/whisper/whisperWorker - Backup.ts — Arbitrary Code Execution Pattern via `new Function` for Dynamic Import (electron/audio/whisper/whisperWorker - Backup.ts:133).
- **MEDIUM** electron/audio/whisper/whisperWorker - Backup2.ts — Arbitrary Code Execution Risk via Dynamic Function Construction (electron/audio/whisper/whisperWorker - Backup2.ts:51).
- **MEDIUM** electron/db/DatabaseManager.ts — Unsafe Dynamic SQL Table Creation via Unvalidated Dimension Input (electron/db/DatabaseManager.ts:672).
- **MEDIUM** electron/ipcHandlers.ts — Execution of external shell script via child_process.execFile (electron/ipcHandlers.ts:4573).
- **MEDIUM** electron/live-interview/CodeExecutor.ts — Server-Side Request Forgery (SSRF) and Arbitrary URL Fetching (electron/live-interview/CodeExecutor.ts:83 & 200).
- **MEDIUM** electron/live-interview/captureWorker.ts — Unsanitized / Arbitrary Path Execution in Python Command Probe (electron/live-interview/captureWorker.ts:131).
- **MEDIUM** electron/live-interview/index.ts — Remote Command Execution Risk in Python Fallback (electron/live-interview/CodeExecutor.ts:237).
- **MEDIUM** electron/logger.ts — Hardcoded Absolute Path Fallback to Static Drive (electron/logger.ts:8).
- **MEDIUM** electron/main/GlobalErrorHandler.ts — Synchronous Blocking I/O in Error Handler (electron/main/GlobalErrorHandler.ts:252).
- **MEDIUM** electron/preload/index.ts — Exposure of sensitive `process.env` properties via `contextBridge` (electron/preload/index.ts:348).
- **MEDIUM** electron/rag/OllamaBootstrap.ts — Unsanitized Base URL Configuration (electron/rag/OllamaBootstrap.ts:10).
- **MEDIUM** electron/services/__tests__/LiveInterview.test.mjs — Code Executor VM and Child Process Fallback Execution Risk (electron/live-interview/CodeExecutor.ts:182).
- **LOW** electron/DonationManager.ts — Hardcoded Encryption Key in electron-store (electron/DonationManager.ts:24).
- **LOW** electron/EnterpriseArchitecture.ts — Loose Type Definitions ('any') (electron/EnterpriseArchitecture.ts:33-50).
- **LOW** electron/IntentClassifier.ts — Unhandled Promise Rejection or Missing Error Boundary in Async Initialization (electron/IntentClassifier.ts:72).
- **LOW** electron/LLMHelper.ts — Use of `any` types throughout streaming chunks and payload definitions (electron/LLMHelper.ts:3125).
- **LOW** electron/LLMHelper.ts — Use of @ts-ignore suppresses type safety checks (electron/LLMHelper.ts:4425).
- **LOW** electron/LLMHelper.ts.orig — Use of @ts-ignore suppresses TypeScript checks (electron/LLMHelper.ts:354).
- **LOW** electron/LLMHelper.ts.orig — Broad Catch and Silent Suppression in Fallback Loops (electron/LLMHelper.ts.orig:2100).
- **LOW** electron/LLMHelper.ts.orig — Use of @ts-ignore in Streaming Chunk Resolution (electron/LLMHelper.ts.orig:2440).
- **LOW** electron/LLMHelper.ts.orig — Use of @ts-ignore in Production Code (electron/LLMHelper.ts.orig:3225).
- **LOW** electron/MeetingPersistence.ts — Use of require() inside async execution flows (electron/MeetingPersistence.ts:49).
- **LOW** electron/MeetingPersistence.ts — Uncaught Promise rejection handling in background workers (electron/MeetingPersistence.ts:133).
- **LOW** electron/ProcessingHelper.ts — Silent Catch Blocks Suppress Error Feedback during RAG & Settings Loading (electron/ProcessingHelper.ts:109).
- **LOW** electron/ScreenshotHelper.ts — Synchronous File System Operations in Constructor (electron/ScreenshotHelper.ts:373).
- **LOW** electron/ai-engine.ts — Broad Exception Catch and Generic Error Logging (electron/ai-engine.ts:50).
- **LOW** electron/audio/ElevenLabsStreamingSTT.ts — Unbounded Reconnect Counter Reset Vulnerability on Flapping Connections (electron/audio/ElevenLabsStreamingSTT.ts:109).
- **LOW** electron/audio/LocalWhisperSTT - Backup.ts — Use of 'any' type cast on audioBuffer property (electron/audio/LocalWhisperSTT - Backup.ts:182).
- **LOW** electron/audio/LocalWhisperSTT - Backup.ts — Hardcoded absolute cache path fallback in spawnWorker (electron/audio/LocalWhisperSTT - Backup.ts:413).
- **LOW** electron/audio/LocalWhisperSTT - backup2.ts — Insecure Temporary File Generation with Predictable Naming (electron/audio/LocalWhisperSTT - backup2.ts:114).
- **LOW** electron/audio/LocalWhisperSTT.ts — Use of new Function for Dynamic Import (electron/audio/LocalWhisperSTT.ts:114).
- **LOW** electron/audio/OpenAIStreamingSTT.ts — Unbounded Ring Buffer Growth Under Extended Network Outages (electron/audio/OpenAIStreamingSTT.ts:474).
- **LOW** electron/audio/OpenAIStreamingSTT.ts — Catch blocks swallowing critical error details (electron/audio/OpenAIStreamingSTT.ts:162).
- **LOW** electron/audio/RestSTT.ts — Uncaught Axios Error Propagation in Asynchronous Upload Handler (electron/audio/RestSTT.ts:318).
- **LOW** electron/audio/SherpaSTT.ts — Unhandled Error Swallowing / Exception Masking in Error Reporter (electron/audio/SherpaSTT.ts:114).
- **LOW** electron/audio/SonioxStreamingSTT.ts — Uncaught Exception in WebSocket ping() Keepalive (electron/audio/SonioxStreamingSTT.ts:365).
- **LOW** electron/audio/WebSpeechSTT.ts — Use of Data URLs with dynamic string interpolation for HTML/JS content in BrowserWindow (electron/audio/WebSpeechSTT.ts:114).
- **LOW** electron/audio/nativeModuleLoader.ts — Use of dynamic `require` with unverified string paths (electron/audio/nativeModuleLoader.ts:200).
- **LOW** electron/audio/whisper/audioResampler.ts — Potential Buffer Over-read or Out-of-Bounds on Unaligned/Truncated Buffers (electron/audio/whisper/audioResampler.ts:13).
- **LOW** electron/audio/whisper/audioResampler.ts — Lack of Validation on inputSampleRate (electron/audio/whisper/audioResampler.ts:6).
- **LOW** electron/audio/whisper/faster_transcriber.py — Unvalidated Input Path Processing (electron/audio/whisper/faster_transcriber.py:53).
- **LOW** electron/audio/whisper/language_filter.py — Unimplemented Language Validation Logic (electron/audio/whisper/language_filter.py:18).
- **LOW** electron/audio/whisper/modelManager.ts — Unhandled Rejection Swallow in configureTransformersCache (electron/audio/whisper/modelManager.ts:63).
- **LOW** electron/audio/whisper/transcript_stabilizer.py — Redundant Conditional Return Branch in TranscriptStabilizer.process (electron/audio/whisper/transcript_stabilizer.py:20).
- **LOW** electron/audio/whisper/whisperWorker -  backup3.ts — Hardcoded Absolute Fallback Path (electron/audio/whisper/whisperWorker -  backup3.ts:25).
- **LOW** electron/audio/whisper/whisperWorker - Backup.ts — Unvalidated IPC Message Payload Processing (electron/audio/whisper/whisperWorker - Backup.ts:140).
- **LOW** electron/audio/whisper/whisperWorker - Backup2.ts — Hardcoded Local Fallback Path for Drive E: (electron/audio/whisper/whisperWorker - Backup2.ts:80).
- **LOW** electron/audio/whisper/whisperWorker - Backup2.ts — Use of 'any' Type Declarations (electron/audio/whisper/whisperWorker - Backup2.ts:24).
- **LOW** electron/audio/whisper/whisperWorker.ts — Use of new Function for Dynamic ESM Import (electron/audio/whisper/whisperWorker.ts:133).
- **LOW** electron/audio/whisper/whisperWorker.ts — Broad Exception Catch Blocks and Untyped Error Handling (electron/audio/whisper/whisperWorker.ts:63).
- **LOW** electron/db/DatabaseManager.ts — Swallowed Exceptions in Migration and Initialization Blocks (electron/db/DatabaseManager.ts:241).
- **LOW** electron/db/seedDemo.ts — Unused Imports and Dead Placeholder Code (electron/db/seedDemo.ts:1).
- **LOW** electron/db/test-db.ts — Unused Module Imports in Test Script (electron/db/test-db.ts:1-3).
- **LOW** electron/ipcHandlers.ts — Broad Exception Catching with Generic Error Propagation (electron/ipcHandlers.ts:2978).
- **LOW** electron/live-interview/LiveInterviewService.ts — Dynamic require of LLMHelper inside asynchronous method (electron/live-interview/LiveInterviewService.ts:246).
- **LOW** electron/live-interview/LiveInterviewService.ts — Uncaught rejection handling in stop() for promises (electron/live-interview/LiveInterviewService.ts:133-144).
- **LOW** electron/live-interview/captureWorker.ts — Catch Block Swallowing Errors Silently (electron/live-interview/captureWorker.ts:121).
- **LOW** electron/live-interview/index.ts — Dynamic require of LLMHelper (electron/live-interview/LiveInterviewService.ts:182).
- **LOW** electron/llm/AssistLLM.ts — Unhandled Promise Rejection/Error Swallowing in Catch Block (electron/llm/AssistLLM.ts:44).
- **LOW** electron/llm/CodeHintLLM.ts — Uncaught Asynchronous Rejection Risk in Async Generator Error Handling (electron/llm/CodeHintLLM.ts:46).
- **LOW** electron/llm/TemporalContextBuilder.ts — Potential Regular Expression Denial of Service (ReDoS) via Complex Alternation / Patterns on Large Unbounded Text (electron/llm/TemporalContextBuilder.ts:51).
- **LOW** electron/llm/VisionPipeline.ts — Unvalidated imagePath passed directly to Sharp and Tesseract worker (electron/llm/VisionPipeline.ts:71).
- **LOW** electron/llm/VisionPipeline.ts — Implicit any typing used for Tesseract worker structures (electron/llm/VisionPipeline.ts:59).
- **LOW** electron/llm/WhatToAnswerLLM.ts — Dynamic CommonJS require inside async generator function (electron/llm/WhatToAnswerLLM.ts:90).
- **LOW** electron/llm/WhatToAnswerLLM.ts — Generic catch block type assertion suppression (electron/llm/WhatToAnswerLLM.ts:114).
- **LOW** electron/llm/postProcessor.ts — Potential ReDoS (Regular Expression Denial of Service) in stripFillerPhrases (electron/llm/postProcessor.ts:251).
- **LOW** electron/llm/postProcessor.ts — Fragile Sentence Boundary Detection via Regex (electron/llm/postProcessor.ts:269).
- **LOW** electron/logger.ts — Silent Error Swallowing in Catch Blocks (electron/logger.ts:13).
- **LOW** electron/main/AnalyticsService.ts — Uncaught Exception or Promise Rejection Handling in setInterval Flush (electron/main/AnalyticsService.ts:122).
- **LOW** electron/main/AnalyticsService.ts — Potential Race Condition on Concurrent Log File Reads and Appends (electron/main/AnalyticsService.ts:401).
- **LOW** electron/main/GlobalErrorHandler.ts — Uncaught Exception Process Continuation Risk (electron/main/GlobalErrorHandler.ts:60).
- **LOW** electron/main/STTErrorHandler.ts — Potential type mismatch or any usage on worker properties (electron/main/STTErrorHandler.ts:51).
- **LOW** electron/main/SafeIPC.ts — Use of 'any' type assertions and catch clauses (electron/main/SafeIPC.ts:167).
- **LOW** electron/main/SidecarManager.ts — Unbounded Map Growth in pendingRequests on Timeout or Drop (electron/main/SidecarManager.ts:400).
- **LOW** electron/onnx/EmbeddingEngine.ts — Unhandled Promise Rejection / Silence in Loading Promise Catch (electron/onnx/EmbeddingEngine.ts:133).
- **LOW** electron/onnx/EmbeddingEngine.ts — Potential Out-of-Bounds Vector Dimension Handling in Cosine Similarity (electron/onnx/EmbeddingEngine.ts:178).
- **LOW** electron/preload/index.ts — Use of `any` types across IPC interfaces (electron/preload/index.ts:18).
- **LOW** electron/rag/OllamaBootstrap.ts — Unrestricted Child Process Execution Binary Path (electron/rag/OllamaBootstrap.ts:31).
- **LOW** electron/rag/RAGManager.ts — Use of CommonJS require() for DatabaseManager inside ESM/TS context (electron/rag/RAGManager.ts:365).
- **LOW** electron/rag/RAGManager.ts — Silent catch blocks suppress critical diagnostic errors (electron/rag/RAGManager.ts:60).
- **LOW** electron/services/CalendarManager.ts — Hardcoded Loopback Port May Fail on Conflict (electron/services/CalendarManager.ts:16).
- **LOW** electron/services/CalendarManager.ts — Insecure Error Handling in Token Exchange JSON Parsing (electron/services/CalendarManager.ts:160).
- **LOW** electron/services/__tests__/DynamicActionPromptInstructionWiring.test.mjs — Source-Grep Test Masking Functional Behavior (electron/services/__tests__/DynamicActionPromptInstructionWiring.test.mjs:1-39).
- **LOW** electron/services/__tests__/E2EParityEvidence.test.mjs — Source-Grep Test Class Limitations (electron/services/__tests__/E2EParityEvidence.test.mjs:10).
- **LOW** electron/services/__tests__/ImagePathValidation.test.mjs — Tests are static source-grep checks rather than behavioural runtime executions (electron/services/__tests__/ImagePathValidation.test.mjs:29).
- **LOW** electron/services/__tests__/LiveInterview.test.mjs — Use of Synchronous File System Operations in Source-Level Tests (electron/services/__tests__/LiveInterview.test.mjs:424).
- **LOW** electron/services/__tests__/RetentionAndHybridRag.test.mjs — Static Source-Grep Test Limitations (electron/services/__tests__/RetentionAndHybridRag.test.mjs:14).
- **LOW** electron/services/__tests__/RetentionUiReachability.test.mjs — Static source-grep tests do not validate runtime behavior (electron/services/__tests__/RetentionUiReachability.test.mjs:12).
- **LOW** electron/services/__tests__/SsrfProtection.test.mjs — Source-Grep Test Pattern Relies on Static String Matching Rather Than Behavioral Execution (electron/services/__tests__/SsrfProtection.test.mjs:32).
- **LOW** electron/services/__tests__/TrialIpcRedaction.test.mjs — Static string inspection test instead of runtime behavioral verification (electron/services/__tests__/TrialIpcRedaction.test.mjs:15).
- **INFO** electron/llm/TemporalContextBuilder.ts — Unsanitized Transcript Text Injection into LLM Context Prompts (electron/llm/TemporalContextBuilder.ts:161).

## Final-gate blockers

- Missing acceptable audit disposition: .env.example
- Missing review evidence reference: .env.example
- Missing acceptable audit disposition: .gitattributes
- Missing review evidence reference: .gitattributes
- Missing acceptable audit disposition: .github/FUNDING.yml
- Missing review evidence reference: .github/FUNDING.yml
- Missing acceptable audit disposition: .github/ISSUE_TEMPLATE/bug_report.yml
- Missing review evidence reference: .github/ISSUE_TEMPLATE/bug_report.yml
- Missing acceptable audit disposition: .github/ISSUE_TEMPLATE/config.yml
- Missing review evidence reference: .github/ISSUE_TEMPLATE/config.yml
- Missing acceptable audit disposition: .github/ISSUE_TEMPLATE/feature_request.yml
- Missing review evidence reference: .github/ISSUE_TEMPLATE/feature_request.yml
- Missing acceptable audit disposition: .github/PULL_REQUEST_TEMPLATE.md
- Missing review evidence reference: .github/PULL_REQUEST_TEMPLATE.md
- Missing acceptable audit disposition: .github/RELEASE_TEMPLATE.md
- Missing review evidence reference: .github/RELEASE_TEMPLATE.md
- Missing acceptable audit disposition: .github/releases/v2.0.8.md
- Missing review evidence reference: .github/releases/v2.0.8.md
- Missing acceptable audit disposition: .github/releases/v2.0.9.md
- Missing review evidence reference: .github/releases/v2.0.9.md
- Missing acceptable audit disposition: .github/releases/v2.2.0.md
- Missing review evidence reference: .github/releases/v2.2.0.md
- Missing acceptable audit disposition: .github/workflows/build-smoke.yml
- Missing review evidence reference: .github/workflows/build-smoke.yml
- Missing acceptable audit disposition: .gitignore
- Missing review evidence reference: .gitignore
- Missing acceptable audit disposition: .gitmodules
- Missing review evidence reference: .gitmodules
- Missing acceptable audit disposition: README.md
- Missing review evidence reference: README.md
- Missing acceptable audit disposition: assets/dashboard-preview.png
- Missing review evidence reference: assets/dashboard-preview.png
- Missing acceptable audit disposition: assets/entitlements.mac.plist
- Missing review evidence reference: assets/entitlements.mac.plist
- Missing acceptable audit disposition: assets/fakeicon/mac/activity.png
- Missing review evidence reference: assets/fakeicon/mac/activity.png
- Missing acceptable audit disposition: assets/fakeicon/mac/settings.png
- Missing review evidence reference: assets/fakeicon/mac/settings.png
- Missing acceptable audit disposition: assets/fakeicon/mac/terminal.png
- Missing review evidence reference: assets/fakeicon/mac/terminal.png
- Missing acceptable audit disposition: assets/fakeicon/win/activity.png
- Missing review evidence reference: assets/fakeicon/win/activity.png
- Missing acceptable audit disposition: assets/fakeicon/win/settings.png
- Missing review evidence reference: assets/fakeicon/win/settings.png
- Missing acceptable audit disposition: assets/fakeicon/win/terminal.png
- Missing review evidence reference: assets/fakeicon/win/terminal.png
- Missing acceptable audit disposition: assets/icon.icns
- Missing review evidence reference: assets/icon.icns
- Missing acceptable audit disposition: assets/icon.png
- Missing review evidence reference: assets/icon.png
- 5440 additional blockers are listed in AUDIT/FINAL_AUDIT_GATE.json.

## Interpretation and limitations

- This report distinguishes inventory, static scans, Gemini semantic reviews, format inspection, human review, and final area sign-offs.
- AI findings and static indicators are not confirmed vulnerabilities until validated against the exact source and execution path.
- A blocked gate means required file dispositions, review-area attestations, or other evidence remain incomplete.
- No source code was changed, and no zero-defect guarantee is made.

Machine-readable evidence: AUDIT/FINAL_AUDIT_REPORT.json
