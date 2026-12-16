# File-level review: `electron/preload.ts`

## Review identity

- Source repository: `10081008sk-cpu/Natively-source-code-`
- Branch: `source-audit-NativelyTrial-1`
- Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`
- Path: `electron/preload.ts`
- Manifest SHA-256: `e77b2422daa87ece21c825ba5f98d7fe0e7f2f88988e9076900fb14d20fd7d3a`
- Git blob SHA: `30fc0638e0f2bb9cc366991e8a376ef2e7dd0c30`
- Size: 87,372 bytes; 1,538 lines.
- Disposition: `AI_REVIEWED` for this exact source hash.
- Review date: 2026-12-16.
- Review method: complete sequential read of all 1,538 lines, followed by cross-file IPC, window-helper, credential, and call-path tracing. Static review only; no runtime execution of this file.

## Purpose and structure

This is the active Electron preload bridge. It imports `contextBridge` and `ipcRenderer`, defines the `ElectronAPI` TypeScript interface, constructs a large `electronAPI` object, and exposes that object to the renderer with `contextBridge.exposeInMainWorld`.

| Range | Contents |
|---|---|
| 1–429 | `ElectronAPI` interface and callback/response types |
| 431–1467 | Exposed API implementation: IPC invoke/send calls and event subscriptions |
| 1468–1497 | Initialization-error fallback bridge |
| 1498–1538 | Renderer console forwarding and verbose-logging listener |

The implementation does not expose the raw `ipcRenderer` object. Individual bridge methods invoke named channels and event subscriptions generally return unsubscribe functions.

## API surface and data flow

Static extraction from the complete file found:

- 250 unique literal `ipcRenderer.invoke` channels.
- 7 `ipcRenderer.send` call sites across 4 unique channels.
- 98 `ipcRenderer.on` call sites across 89 unique event channels.
- The main `ipcHandlers.ts` file contains 269 `safeHandle` registrations; keybind channels are registered separately by `KeybindManager.ts`.

Primary flow:

1. A renderer calls a method on `window.electronAPI`.
2. The preload method passes its arguments to `ipcRenderer.invoke` or `ipcRenderer.send`.
3. The main process handles the channel in `ipcHandlers.ts`, `main.ts`, or a dedicated registration module.
4. Main-to-renderer events arrive through `ipcRenderer.on`; the preload callback wrapper forwards the payload and returns a listener-removal callback.

## Active consumers and dependency trace

The following inspected window constructors use the compiled `preload.js` produced from this file:

- `electron/WindowHelper.ts:215-220,366-373` — launcher and overlay.
- `electron/WindowManager.ts:71-82`.
- `electron/SettingsWindowHelper.ts:194-199`.
- `electron/ModelSelectorWindowHelper.ts:151-155`.
- `electron/CropperWindowHelper.ts:422-426`.

All inspected windows set `contextIsolation: true` and `nodeIntegration: false`. They share the same broad bridge; no per-window capability subset is applied in these constructors.

The alternative `electron/preload/index.ts` and `electron/main/SafeIPC.ts` are not referenced by the inspected main entrypoint or window helpers. The active main entrypoint calls `initializeIpcHandlers` (`electron/main.ts:4482-4493)); the active handler wrapper is in `electron/ipcHandlers.ts:32-40`.

## Findings and follow-up items

### PRELOAD-001 — P2 — Stale Speechmatics credential response type

**Evidence**

- `electron/preload.ts:77-85` declares `hasSpeechmaticsKey`, `sttSpeechmaticsKey`, and `speechmaticsKeyMask` in the `getStoredCredentials` response type.
- `electron/ipcHandlers.ts:1588-1635` returns credential-presence/masked fields for other providers but does not return those Speechmatics fields.
- `src/components/SettingsOverlay.tsx:454-459` migrates an existing Speechmatics selection to Sherpa.

**Impact**

The TypeScript bridge contract is stale relative to the main-process payload. Renderer code relying on these optional Speechmatics fields can receive `undefined`. The inspected handler does not return the raw Speechmatics key, so this is not evidence of a current secret leak.

**Recommended repair after audit**

Align the response type with the actual payload. Remove the unused Speechmatics bridge methods if the provider is retired, or implement a deliberate non-secret status contract. Do not return raw API keys to the renderer.

### PRELOAD-002 — P3 — Dormant alternative IPC bridge has a protocol mismatch

**Evidence**

- `electron/preload/index.ts:155-215` sends `ipc:invoke` and `ipc:send` messages.
- `electron/main/SafeIPC.ts:75-108` listens for `ipc:message`, `ipc:response`, and `ipc:port`; those channel names do not match the alternative preload's `ipc:invoke`/`ipc:send` protocol.
- The active window helpers listed above load `preload.js`, not `preload/index.js`.
- No SafeIPC initialization/reference was found in the inspected `main.ts`, `ipcHandlers.ts`, or window helpers.
- `SafeIPC.ts:109-166` does not perform sender/origin authorization either.

**Impact**

This is dormant/unwired code, not an active runtime exploit path established by this review. It must not be counted as the security layer protecting the current IPC bridge. If the alternative bridge is ever activated, it needs protocol alignment and explicit sender authorization.

**Recommended repair after audit**

Either remove the unused implementation or complete the migration with tests, sender/frame authorization, and a documented channel allowlist. Keep the current active IPC trust-boundary finding `MAIN-001` open until the active handler layer is fixed.

### PRELOAD-003 — OPEN REVIEW — IPC channel names without a primary-handler match

**Evidence**

- `electron/preload.ts:550` invokes `log-ui-event`.
- `electron/preload.ts:619` invokes `toggle-advanced-settings`.
- The three Speechmatics methods at `electron/preload.ts:721-723` invoke Speechmatics-specific channels.
- These exact channel names were not found in the primary `ipcHandlers.ts`/main registration search. Keybind channels were separately resolved in `KeybindManager.ts`.

**Disposition**

Do not yet label these channels as confirmed broken: the whole-repository handler/caller search is still required. The Speechmatics bridge is likely stale given the UI migration and the existing `STT-006`/`MAIN-005` findings. Keep the unresolved channel list in the P0/P1 IPC follow-up queue.

### PRELOAD-004 — BLOCKED — Profile upload downstream validation cannot be completed

**Evidence**

- `electron/preload.ts:1332-1341` passes renderer-supplied file paths to the profile upload IPC methods.
- `electron/ipcHandlers.ts:3644-3685,3752-3795` forwards those paths to the KnowledgeOrchestrator ingestion methods.
- `.gitmodules:1-5` declares a `premium` submodule, but the approved source tree has no matching root gitlink. The declared repository is not accessible through the connected GitHub account.

**Disposition**

The path-taking bridge and IPC handler are visible, but the downstream KnowledgeOrchestrator implementation is outside the auditable source snapshot. Do not claim that downstream path validation is safe or unsafe until the exact premium submodule commit is available. This is the existing `INT-001` scope blocker.

## Cross-file findings retained (not duplicated)

- `MAIN-001` — P1: shared privileged bridge and missing central sender/frame authorization. Supporting evidence: this file exposes the bridge; `ipcHandlers.ts:32-40` registers handlers without a common sender check; all inspected windows load the same bridge.
- `MAIN-002` — P1: renderer-triggered local image preview accepts a path; this preload exposes the corresponding method.
- `MAIN-005` / `STT-006` — STT provider wiring and stale Speechmatics/Local Whisper bridge methods.
- `MAIN-007` — screenshot deletion path validation issue; this preload exposes the method.
- `MAIN-008` — renderer console forwarding; verbose logs are forwarded to main and require continued redaction review.

## Positive controls observed

- Raw `ipcRenderer` is not exposed to the renderer.
- The inspected BrowserWindow helpers set context isolation on and Node integration off.
- `openExternal` is constrained by a main-process allowlist.
- The inspected `get-stored-credentials` handler returns masked/presence data rather than raw provider secrets.
- Most event subscription methods return cleanup functions.

## Review limits

- This is a static source review bound to the exact SHA-256 above.
- It does not prove all IPC channels are authorized; the unresolved channels and the active `MAIN-001` trust-boundary finding remain open.
- The premium submodule is missing from the approved tree, blocking downstream profile-ingestion review.
- The first validation run passed both TypeScript configurations, but its ESLint path error stopped the Node test step. A corrected validation run is queued; no runtime test result is claimed here.
- No Natively source files were modified.
