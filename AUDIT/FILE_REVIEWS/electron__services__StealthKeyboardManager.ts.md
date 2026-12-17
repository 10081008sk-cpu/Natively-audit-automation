# AI semantic review: electron/services/StealthKeyboardManager.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T00:21:45.552005+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 9bccea1fb5b6c4c61d75d47c8d14b2c9fbf9ff96f90958524d1f04ba2d0484c6
- Bytes: 17997
- Lines: 392

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the StealthKeyboardManager class implementation within the Electron main process (electron/services/StealthKeyboardManager.ts). The class manages macOS CoreGraphics event taps ('stealth typing mode') via a native Rust bridge, allowing the application to intercept and route user keystrokes directly to a specified overlay window without losing focus of the active foreground application. The code contains robust concurrency safeguards, token-based window lifecycle tracking, optimistic state handling, and proper cleanup mechanisms.",
  "responsibilities": [
    "Manage the lifecycle of the macOS CGEventTap native module instance.",
    "Enforce proper scoping of intercepted keystroke IPC broadcasts to prevent data leakage across windows.",
    "Handle permission checks and deep linking to macOS Accessibility settings.",
    "Implement idle timeouts and auto-stop capabilities to avoid trapped keyboard events if the renderer or user disengages.",
    "Coordinate auxiliary window hiding when stealth mode activates."
  ],
  "execution_flows": [
    {
      "flow_name": "Stealth Tap Activation (`start()`)",
      "steps": [
        "Checks for native module and active state.",
        "Optimistically sets `active = true` and broadcasts `stealth-tap-state` active status to avoid race conditions with fast initial callbacks.",
        "Invokes `this.tap.start(callback)` binding the native threadsafe function.",
        "Hides auxiliary windows via `hideAuxWindowsForStealth()`.",
        "Arms the idle auto-disengage timer."
      ]
    },
    {
      "flow_name": "Captured Key Processing (`handleCapturedKey()`)",
      "steps": [
        "Receives event objects from the native worker thread.",
        "Checks for escape key (keyCode 53) down-events to instantly send the key and trigger `stop()`.",
        "Drops events if no longer active, resets idle timeout, and dispatches the key payload via `sendKeyToOverlay()`."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "dependency_or_caller": "electron/audio/nativeModuleLoader.ts",
      "relationship": "Imports `loadNativeModule` and `CapturedKey` type to instantiate `StealthKeyboardTap`."
    },
    {
      "dependency_or_caller": "electron/verboseLog.ts",
      "relationship": "Imports `isVerboseLogging` for debug logs."
    }
  ],
  "findings": [],
  "positive_controls": [
    "Window registration uses a monotonic token (`overlayRegistrationToken`) paired with window 'closed' listeners to prevent WebContents identity recycling bugs from nullifying active window references.",
    "Keystroke events are strictly scoped to the designated `overlayWebContents` rather than broadcast globally across all windows, preventing sensitive input leakage.",
    "Optimistic state setting during `start()` prevents race conditions where the first fast native callback drops input events.",
    "Proper cleanup and error rolling back occur if `tap.start()` throws or returns false.",
    "Idle auto-disengage timeout acts as a fallback to prevent stranded event taps if the renderer crashes or hangs."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "Runtime verification on macOS with physical Accessibility permissions and native module bindings has not been executed."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-392",
      "model_ranges": [
        [
          1,
          392
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review covering only the supplied file and immediate context. Native module code in Rust was not audited beyond type interfaces."
  ]
}
