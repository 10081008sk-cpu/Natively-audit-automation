# Partial file review: `electron/ipcHandlers.ts`

<badge color="warning">REVIEW_IN_PROGRESS — not a file-level sign-off</badge>

## Review identity

- Source repository: `10081008sk-cpu/Natively-source-code-`
- Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`
- Git blob SHA: `a6112bafe3bac00a7200aacd3329e104e195e076`
- File size: 4,702 lines.
- Static registration inventory: 269 unique `safeHandle` channel registrations.
- Evidence map: `AUDIT/IPC_CHANNEL_MAP.md`.
- This report covers selected high-risk ranges and cross-file paths only. The complete 4,702-line file has **not** been read end-to-end; the manifest remains `STATIC_REVIEWED`, not `AI_REVIEWED`.

## Reviewed ranges

- 1–90: imports and `safeHandle` wrapper.
- 140–270: window dimension handlers, screenshot deletion, screenshot preview.
- 300–420: image-file analysis and Gemini chat.
- 1440–1588: custom-provider save and credential response.
- 1575–1760: STT provider and custom STT configuration.
- 2100–2325: STT settings and Local Whisper model operations.
- 2480–2580: execution engine and model selection.
- 2770–2805: external URL opening.
- 3285–3310: service-account file picker.
- 3600–3800: profile and JD file ingestion.
- 4140–4235: knowledge-file picker and parsing.
- 4480–4610: legacy live-interview transcription/code execution and Whisper download.

## Architecture and authorization

- `safeHandle` at `electron/ipcHandlers.ts:32-40` removes any prior handler and registers an `ipcMain.handle`; it does not centrally validate `event.sender`, `senderFrame`, origin, or window identity.
- Explicit owner-window identity checks were observed in `update-content-dimensions` and `update-content-dimensions-centered` (`154-195`). The other reviewed handlers do not inherit that check.
- Streaming handlers use `event.sender` to send responses; this is not sender authorization.
- The active preload is shared by multiple windows. A handler's existence in this file does not prove that its channel is exposed; compare against `IPC_CHANNEL_MAP.md`.

## High-risk findings and cross-references

### Existing MAIN-001 — P1 — No central IPC sender/frame authorization

The shared `safeHandle` wrapper performs registration only. Per-handler checks are inconsistent. Keep the existing finding open until every privileged channel has explicit sender/window authorization or is intentionally main-process-only.

### Existing MAIN-002 — P1 — Unrestricted local-file read through image preview

- `ipcHandlers.ts:242-248` forwards the renderer-supplied path to `appState.getImagePreview()`.
- `electron/main.ts:3860-3862` delegates to `ScreenshotHelper.getImagePreview()`.
- `electron/ScreenshotHelper.ts:766-788` uses `existsSync`, `stat`, and `readFile` without a screenshot-directory or queue-ownership restriction.
- The renderer bridge exposes this operation. This remains an unrestricted local-file read.

### Existing SEC-002 — P1 — Symlink bypass in image-file path containment

- `ipcHandlers.ts:389-403` checks `path.resolve(filePath)` against the lexical userData prefix.
- It does not canonicalize with `realpath`; a symlink below userData can point outside the allowed directory before the downstream image reader opens it.

### Existing MAIN-007 plus new FS-002 — P1 — Screenshot deletion scope is too broad

- `ipcHandlers.ts:203-212` checks only that the resolved path is lexically below userData.
- It does not require the target to be inside the screenshot directories or present in an app-owned screenshot queue.
- `ScreenshotHelper.deleteScreenshot()` calls `fs.promises.unlink(path)` (`electron/ScreenshotHelper.ts:790-809`).
- Therefore any file under userData can be deleted through this bridge, including credentials/configuration files. A symlinked parent directory can also defeat the lexical containment check.
- Existing MAIN-007 already records the symlinked-parent issue; FS-002 records the broader userData deletion scope.

### FS-001 — P1 — Local Whisper model deletion has path traversal

- Active preload: `electron/preload.ts:726` exposes `localWhisperDeleteModel(modelId: string)`.
- IPC: `electron/ipcHandlers.ts:2241-2244` accepts a renderer string and calls `deleteModel(modelId)` without a runtime allowlist.
- `electron/audio/whisper/modelManager.ts:167-173` constructs `path.join(cacheDir, modelId)` and calls `fs.rmSync(modelDir, { recursive: true, force: true })`.
- The `WhisperModelId` TypeScript type is not runtime validation; the IPC handler accepts `string` and loads the module dynamically.
- A traversal model ID can resolve outside the Whisper cache and cause recursive deletion of user-accessible data.

### NET-004 — P1 — Active Custom Provider path bypasses SSRF validation

See `AUDIT/FILE_REVIEWS/LLMHelper_custom_provider_path.md`. The active `save-custom-provider` and `set-model` bridge methods lead to custom-provider `fetch()` requests without main-process destination validation.

### NET-005 — P2 — Conditional Curl-provider SSRF validator bypass

The Curl-provider validator allows HTTP to any `127.*` host, does not resolve DNS targets, and does not revalidate redirects. The switch-to-Curl handler was not found in the active preload; retain as conditional.

### STT-010 — P2 — Local Whisper model ID is not runtime-allowlisted before remote loading

- `ipcHandlers.ts:2251-2290` accepts a string `modelId` and passes it into `buildWorkerInitMessage()`.
- `electron/audio/whisper/inferenceConfig.ts:53-70` forwards the raw model ID.
- `electron/audio/whisper/whisperWorker.ts:148-181` enables `env.allowRemoteModels = true` and loads the supplied model ID through the Transformers pipeline.
- A static model catalog exists, but the IPC/worker boundary does not enforce it. This permits unintended remote model downloads and resource consumption if a renderer supplies an arbitrary model ID.

### Existing OBS-001 — Premium behavior policy unresolved

`isProOrTrialActive()` returns `true` in the reviewed handler module. This bypasses premium gating; retain as a product/license policy decision, not as a confirmed security vulnerability without the intended release policy.

### Existing STT findings — Local Whisper/Speechmatics remnants

- `set-stt-provider` still accepts `local-whisper` and `speechmatics` (`1699`).
- The legacy `live-interview:transcribe-audio` handler (`4484-4535`) tries a local Whisper server and then falls back to Groq. That channel is not exposed by the active preload in the inspected map.
- `whisper-download-model` (`4568-4607`) has a model-name allowlist and uses `execFile`; this specific download handler is safer than the unvalidated Local Whisper model-manager delete/download path.

### Existing INT-001 — Premium submodule blocks downstream profile-ingestion review

- `profile:upload-resume` and `profile:upload-jd` accept renderer-supplied file paths and pass them to the KnowledgeOrchestrator.
- The premium submodule is declared but absent from the approved tree; downstream ingestion/path validation cannot be inspected.

## Positive controls observed

- `open-external` (`2773-2792`) permits only a narrow HTTPS Gmail path or macOS system-preferences scheme.
- `get-stored-credentials` returns masked/presence data rather than raw provider secrets in the reviewed handler.
- Service-account and profile file selection uses native file dialogs.
- `whisper-download-model` uses a fixed model allowlist and `execFile`, not a shell-interpolated command.

## Remaining review work

This file is still incomplete. Continue with the unreviewed handler ranges, and for each of the 269 channels trace its preload caller, renderer call site, argument validation, sender authorization, downstream service, filesystem/network/process effects, and error handling. Do not change the manifest disposition until the full file and its callers/callees are reviewed.
