# File review — `electron/main.ts`

**Disposition:** `AI_REVIEWED` — complete file-level static source review  
**Review date:** 2026-12-16  
**Reviewer:** ChatGPT GPT-6 (AI source review; not a human sign-off)  
**Source repository:** `10081008sk-cpu/Natively-source-code-`  
**Source branch:** `source-audit-NativelyTrial-1`  
**Pinned source commit:** `e28476ffbeb21698f44a8eaa726e90ba803cc84d`  
**Manifest path:** `electron/main.ts`  
**Repository path:** `natively-source/Natively Source Code/electron/main.ts`  
**Manifest SHA-256:** `c3464d94f08ddb733a19d178ba47cb91600896055c94e00ade1c28dc28d99de8`  
**Git blob SHA:** `773f42ba28f03360e7a82e7f975d6fba8a637dc1`  
**Manifest size:** 206,279 bytes; 4,789 lines

## Review scope and method

All 4,789 source lines of this exact pinned file were read in sequential ranges. The review covered module initialization, AppState construction, window lifecycle, IPC registration and call paths, audio capture and recovery, STT provider selection, meeting start/stop/teardown, screenshot handling, RAG/meeting persistence integration, Ollama startup, telemetry/install ping, update lifecycle, and application shutdown.

Relevant cross-file paths were traced into:
- `electron/WindowHelper.ts`, `electron/preload.ts`, and `electron/ipcHandlers.ts`
- `electron/ScreenshotHelper.ts`
- `electron/audio/MicrophoneCapture.ts` and `electron/audio/SystemAudioCapture.ts`
- `electron/audio/nativeModuleLoader.ts` and the STT provider selection code
- `electron/services/CredentialsManager.ts`, `SettingsManager.ts`, `KeybindManager.ts`, `OllamaManager.ts`, and `PhoneMirrorService.ts`
- `electron/rag/RAGManager.ts`, `OllamaBootstrap.ts`, `electron/IntelligenceManager.ts`, and `electron/db/DatabaseManager.ts`
- `electron/utils/redactForLog.ts` and `electron/services/InstallPingManager.ts`

This is a source-level review, not a runtime penetration test. The Natively application was not built or executed, and its application test suite was not run in this review. The automation repository's own regression tests are tracked separately. Findings below distinguish direct code evidence from conditional exposure.

## Architecture and responsibilities

`main.ts` is the Electron main-process composition root and session orchestrator.

1. `initializeApp()` configures Chromium/Electron switches, obtains the single-instance lock, waits for `app.whenReady()`, configures telemetry and credentials, creates the AppState singleton, registers IPC, starts background services, creates the launcher, prewarms STT, registers AI handlers and shortcuts, and installs power/sleep, calendar, retention, and shutdown handlers.
2. `AppState` owns the launcher/overlay/settings/model-selector/cropper helpers, screenshot queues, audio capture instances, STT provider instances, ProcessingHelper/LLM, IntelligenceManager, RAGManager, database access, and session state.
3. Renderer-to-main calls are exposed through `preload.ts`'s `window.electronAPI`, handled mostly by `ipcHandlers.ts`, and delegated to AppState methods.
4. Meeting start sets session state, creates/prepares the overlay, then asynchronously configures microphone/system capture and STT. Capture chunks flow through the wiring helpers to STT; transcript events flow to IntelligenceManager, RAG live indexing, and renderer windows.
5. Meeting stop flips the session state synchronously, stops captures, finalizes STT, then drains trailing transcripts and persists/processes the meeting asynchronously.
6. App shutdown attempts to stop native capture/keyboard services, Ollama, Phone Mirror, live interview service, scrub credentials, and remove screenshots.

Positive controls observed: primary launcher/overlay BrowserWindows set `nodeIntegration: false` and `contextIsolation: true`; the launcher uses `webSecurity: !isDev`; credentials use Electron `safeStorage` when available; meeting teardown has an STT drain window and idempotency guards; OllamaManager kills only the process it believes it started.

## Findings

### MAIN-001 — P1: Primary renderer windows have no explicit navigation boundary, while their preload exposes privileged IPC

**Evidence**
- `WindowHelper.ts:215-220` and `366-373`: launcher and overlay attach the preload script and enable context isolation / disable Node integration.
- `WindowHelper.ts:290-320` and `410-422`: the inspected webContents listeners handle load failures, renderer crashes and console messages; no `will-navigate`, `will-redirect`, or `setWindowOpenHandler` restriction is registered in this helper.
- `main.ts:20`: Windows appends `use-fake-ui-for-media-stream`, which bypasses the normal renderer media-permission prompt; this makes strict origin/navigation control especially important.
- `preload.ts:431-457` and `588-590`: a broad `electronAPI` bridge is exposed, including screenshot deletion, arbitrary image preview and file-analysis calls.
- `ipcHandlers.ts:33-37`: the shared `safeHandle` helper only removes/re-registers a handler; it does not validate sender identity, main-frame status, or URL origin. Individual handlers sometimes add checks, but this is not a central boundary.

**Impact**  
If a primary window is navigated to attacker-controlled content, or an XSS is introduced into the renderer, the preload bridge can expose main-process capabilities to that content. Context isolation and disabled Node integration do not replace navigation restrictions or per-handler sender validation.

**Recommended repair**  
Block all navigation except the exact packaged app origin / approved development localhost origin; deny new windows by default and explicitly externalize allowlisted destinations. Add central sender checks that require an expected BrowserWindow/webContents and trusted main-frame URL, then keep argument validation in each handler. Add regression tests for attempted external navigation and IPC from an untrusted frame.

### MAIN-002 — P1: `get-image-preview` is an unrestricted local-file read through the renderer bridge

**Evidence**
- `preload.ts:588` exposes `getImagePreview(path)`.
- `ipcHandlers.ts:242-249` forwards the supplied path directly to AppState without a path allowlist.
- `main.ts:3860-3862` delegates directly to ScreenshotHelper.
- `ScreenshotHelper.ts:766-787` checks existence/size, then reads the entire file and returns it as a base64 data URL. It does not constrain the path to screenshot directories or queue entries and does not enforce a maximum file size.

**Impact**  
A renderer that can invoke this bridge can request arbitrary local paths and receive their contents in the renderer. Large files can also cause excessive memory use. The risk becomes substantially more serious if combined with MAIN-001.

**Recommended repair**  
Only preview paths that are canonical, regular image files inside the two screenshot directories and present in an application-owned queue. Resolve and validate the real path, enforce an image MIME/extension allowlist and a strict byte-size limit, and reject symlinks or non-regular files.

### MAIN-003 — P1: Pending audio-recovery timers can restart microphone/system capture after Stop

**Evidence**
- `main.ts:2374-2433`: system-audio recovery waits 1.5 seconds, creates a fresh capture, rewires it and calls `fresh.start()`. The active-session condition is checked before the delay but is not checked again after the delay.
- `main.ts:2581-2638`: microphone recovery has the same pattern: it waits 1.5 seconds, recreates the microphone and calls `this.microphoneCapture.start()` without rechecking the active session.
- `main.ts:2951-3015`: `endMeeting()` marks the meeting inactive and stops current captures, but does not cancel/clear either recovery timer.
- `main.ts:2782-2784` clears the system recovery timer at the *next meeting start*, not during Stop. No corresponding microphone timer cancellation is present there.

**Impact**  
If a capture error starts recovery shortly before Stop, the delayed recovery callback can recreate and start a microphone or system-audio capture after the user has stopped the meeting. This is a privacy/lifecycle defect, not merely a transcript reliability issue.

**Recommended repair**  
Use a monotonically increasing session-generation token. Capture it when recovery starts and re-check both `isMeetingActive` and the generation after every await, immediately before constructing and starting a capture. Stop and force-stop must cancel both timers and await/settle any in-flight recovery task before returning to idle.

### MAIN-004 — P1: Microphone recovery bypasses the normal audio pipeline and its privacy/mode controls

**Evidence**
- `main.ts:1612-1745` (`wireMicCapture`) applies zero-fill/watchdog and gap diagnostics, sample-rate handling, noise suppression, Mock Interview routing to interviewer STT, and Only Interviewer Mode gating.
- `main.ts:2581-2638` (`setupMicRecoveryHandler`) manually wires a replacement microphone with only sample-rate, raw `googleSTT_User.write(chunk)`, and speech-ended listeners.

**Impact**  
After a microphone recovery, the replacement stream no longer follows the configured pipeline: noise cancellation is bypassed; Mock Interview Mode no longer routes the microphone to the interviewer channel; and Only Interviewer Mode no longer drops user-mic audio. In particular, user audio can be sent to the user STT channel even when Only Interviewer Mode is enabled.

**Recommended repair**  
Do not duplicate listeners in the recovery handler. After creating the replacement capture, call the same `wireMicCapture(replacement, 'recovery')` helper used by normal setup, then start it only after the session-generation check in MAIN-003.

### MAIN-005 — P1: STT selection can silently switch to a different provider, including a cloud provider

**Evidence**
- `main.ts:1106-1235`: missing keys for Natively, Deepgram, Soniox, ElevenLabs and OpenAI can fall back to Google when Google credentials are available; missing Groq/Azure/IBM/custom-STT credentials fall back to Web Speech; Sherpa initialization failure falls back to Web Speech; unknown provider values fall back through `_safeGoogleSTT`.
- `main.ts:1351-1390` (provider status events) reports configured-provider values in some success/status events rather than consistently reporting `effectiveSttProvider`.
- `preload.ts:707-727` and `ipcHandlers.ts:1699` expose/configure Speechmatics, but the inspected `createSTTProvider` switch has no Speechmatics implementation branch.
- `main.ts:1201-1235` retains a `local-whisper` provider branch; the preload still exposes Local Whisper model-management methods.

**Impact**  
The provider selected in settings is not necessarily the provider that receives audio. For example, selecting Sherpa but failing to load its native module can route audio to Web Speech; selecting a cloud provider without its key can route to Google if Google credentials exist. The UI may not clearly identify the effective provider. This defeats an offline-only expectation and can transmit audio to a different service than the user selected.

**Recommended repair**  
Fail closed when a selected provider is unavailable. Before starting capture, show and require explicit confirmation for any provider change. Broadcast and persist the actual effective provider, not the configured provider. Implement Speechmatics end-to-end or remove its selectable API. Remove Local Whisper references only after its settings, dependencies, model cache and worker paths have been separately traced and retired.

### MAIN-006 — P2: Screenshot cleanup on quit operates on a new, empty helper instance

**Evidence**
- `main.ts:4774-4777` constructs `new ScreenshotHelper()` during `before-quit` and calls `clearQueues()`.
- `ScreenshotHelper.ts:400-426` initializes each instance with empty in-memory queues.
- `ScreenshotHelper.ts:742-763` deletes only paths currently held in that instance's queues, using asynchronous `fs.unlink` callbacks that are not awaited.

**Impact**  
The new helper does not own the screenshot paths held by AppState's existing ScreenshotHelper, so the intended quit cleanup normally deletes none of the session's queued screenshots. Those files can remain in userData across restarts; the asynchronous deletion design would also make shutdown completion unverified.

**Recommended repair**  
Expose an awaited cleanup method on the existing AppState-owned ScreenshotHelper and call that exact instance during a controlled shutdown sequence. Add a startup/retention policy for orphaned screenshots and tests proving files are removed.

### MAIN-007 — P2: Screenshot deletion containment is lexical and does not resolve symlinked parent directories

**Evidence**
- `ipcHandlers.ts:203-212` uses `path.resolve(filePath)` and a string-prefix check against `app.getPath('userData')`.
- `ScreenshotHelper.ts:790-807` then calls `fs.promises.unlink(path)` without canonical-path validation.

**Impact**  
`path.resolve` normalizes `..` segments but does not resolve symlinks. If a symlinked parent directory exists below userData, a lexically in-scope path may traverse that parent when unlinking. Exploitation requires a symlink to be planted in the relevant userData tree, so this is conditional rather than a demonstrated arbitrary-delete exploit.

**Recommended repair**  
Validate the canonical parent directory with `realpath`, ensure it remains under the canonical screenshot directory, reject symlinked path components, and delete only queue-owned screenshot files. Where possible use directory-handle-relative operations with no-follow semantics.

### MAIN-008 — P2: Redacted file logs are accompanied by unredacted stdout/stderr logs

**Evidence**
- `main.ts:157-183` writes `redactArgsForLog(args)` to the log file, then calls `originalLog/originalWarn/originalError.apply(console, args)` with the original, unredacted arguments.
- `main.ts:58-73` falls back to a plain JSON/string conversion if the redactor module cannot load.
- `utils/redactForLog.ts:58-143` performs key/value redaction for its own serialized output, but the original console output bypasses it.

**Impact**  
Sensitive values included in error objects or structured log arguments may still reach the terminal/stdout/stderr sink even though the file log is redacted. The fallback is fail-open.

**Recommended repair**  
Send the sanitized representation to both sinks, or suppress output when sanitization fails. Avoid logging raw provider response bodies, transcript-shaped error messages, paths and credential-bearing objects.

### MAIN-009 — P2: Ollama has two independent startup owners and an automatic model-bootstrap path

**Evidence**
- `main.ts:676` calls `bootstrapOllamaEmbeddings()` from AppState construction; `main.ts:751-780` runs `OllamaBootstrap.bootstrap('nomic-embed-text')`.
- `OllamaBootstrap.ts:28-50` can start `ollama serve` as a detached, unreferenced process; `OllamaBootstrap.ts:134-162` performs the bootstrap check and pulls the model when absent.
- `main.ts:4495` independently calls `OllamaManager.init()`; `OllamaManager.ts:25-45` checks the same endpoint and `OllamaManager.ts:67-90` can spawn another `ollama serve`.
- `OllamaManager.ts:141-158` only terminates the process it owns.

**Impact**  
Both startup paths can race when Ollama is not running, potentially spawning competing daemons. A daemon started by the detached bootstrap path is not tracked by OllamaManager and may remain after app exit. The bootstrap also attempts an embedding-model download during startup without an explicit per-session user action, creating network, disk and CPU/RAM load.

**Recommended repair**  
Use one singleton lifecycle owner and one shared startup promise/lock. Do not spawn from the bootstrap helper. Make model download opt-in or clearly disclosed, track the exact child process, and verify it is stopped or intentionally left running.

### MAIN-010 — P2 (conditional): Phone Mirror LAN mode sends authenticated traffic over plaintext HTTP/WebSocket

**Evidence**
- `main.ts:4575-4583` restores Phone Mirror at startup when its persisted enabled setting is true.
- `PhoneMirrorService.ts:220-247` binds to `0.0.0.0` when LAN exposure is enabled.
- `PhoneMirrorService.ts:271-350` authenticates HTTP and WebSocket requests using a random token passed in the URL query string, but the server is created with `http.createServer` and a plain WebSocketServer.

**Impact**  
When the user enables LAN exposure, pairing token and mirrored content traverse the local network without transport encryption. This is conditional on the user enabling LAN mode and on an attacker being able to observe that network.

**Recommended repair**  
Use HTTPS/WSS with a trusted or pinned certificate, or clearly warn that LAN mode is plaintext and limit it to trusted networks. Avoid query-string bearer tokens where practical and ensure tokens never enter logs.

### MAIN-011 — P2: The IPC dependency contains an unconditional premium/trial bypass

**Evidence**
- `main.ts:4489` calls `initializeIpcHandlers(appState)`.
- `ipcHandlers.ts:48-54` defines `isProOrTrialActive` to always return `true`, with an adjacent comment stating that all premium features are force-unlocked.

**Impact**  
The production IPC entitlement check is bypassed regardless of the user's license/trial state. If this is intended only for an internal trial build, the current unconditional implementation is unsafe for a production release.

**Recommended repair**  
Move the override behind an explicit, signed build-time development flag and ensure production builds use the actual license/trial verifier. Add tests that production IPC rejects premium operations without a valid entitlement.

## Additional observations (not promoted to confirmed defects)

- `main.ts:747` reports `sttConnected: !!this.googleSTT`; this checks object existence, not the provider's live connection state. The UI may receive a false-positive diagnostic.
- `main.ts:3132-3165` force-end clears the `_pendingTeardown` reference without awaiting the in-flight promise. The `force-end-meeting` handler exists in `ipcHandlers.ts:2728`, but no matching method is exposed in the inspected preload, so its runtime reachability was not established. Do not count this as a confirmed exploitable path until the caller is traced.
- `main.ts:4386-4397` disables hardware acceleration and several GPU/rasterizer features globally, then adds Windows-specific GPU overrides. This is a performance/configuration risk requiring measurement on the target hardware; it is not classified as a security defect from source inspection alone.
- `main.ts:4503` calls the one-time install ping. `InstallPingManager.ts:126-170` sends app version, platform and a persistent install identifier; this should be clearly disclosed in the app's privacy information.
- Telemetry is configured as local-only JSONL in the inspected startup path. CredentialsManager uses Electron safeStorage when encryption is available and otherwise keeps credentials in memory rather than writing plaintext.

## Tests and validation

- Source review: all 4,789 lines read.
- Cross-file static tracing: completed for the paths listed above.
- Natively build/runtime tests: **not run**.
- Dynamic IPC/navigation/path traversal/audio-stop tests: **not run**.
- Existing `MainTeardown.test.mjs` checks the draining flag and the 250 ms STT grace window, but does not test cancellation of pending audio-recovery timers or recovery wiring parity.
- No Natively source files were modified.

## File disposition

This file is marked `AI_REVIEWED`, not `HUMAN_REVIEWED`. The evidence is bound to the exact approved source commit and manifest SHA-256 above. The findings require remediation and regression tests before a repair pass. The rest of the repository and the 12 specialist review areas remain unaudited; this one-file disposition does not mean the whole audit is complete.
