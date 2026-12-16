# AI semantic review: electron/audio/WebSpeechSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:13:09.470516+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 56366ddc7058500189df9d3c53676bef2116ce2caf53348201782c6341777f6e
- Bytes: 4162
- Lines: 141

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed WebSpeechSTT.ts, an Electron-based implementation of Speech-to-Text utilizing hidden BrowserWindows running the browser Web Speech API. The class coordinates between hidden renderer webContents and main-process IPC handlers using a static content ID routing map.",
  "responsibilities": [
    "Manage lifecycle of hidden BrowserWindow instances for capturing speech recognition via the browser Web Speech API.",
    "Register and handle global main-process IPC events ('web-speech-transcript', 'web-speech-error') routing data back to correct WebSpeechSTT instance listeners.",
    "Expose standard STT control methods (start, stop, setRecognitionLanguage, write, etc.)."
  ],
  "execution_flows": [
    {
      "flow_name": "Initialization and Global IPC Registration",
      "steps": [
        "Constructor checks static flag `WebSpeechSTT.ipcReady`.",
        "If false, registers global handlers via `ipcMain.on` for 'web-speech-transcript' and 'web-speech-error'."
      ]
    },
    {
      "flow_name": "Start and Hidden Window Creation",
      "steps": [
        "Calling `start()` sets `_isActive = true` and invokes `createHiddenWindow()`.",
        "A hidden `BrowserWindow` is spawned with `contextIsolation: true` and a preload script path.",
        "An inline HTML payload containing the Web Speech API script is loaded using a data URL.",
        "The webContents ID is mapped in `instancesByContentsId`."
      ]
    },
    {
      "flow_name": "Transcript/Error Event Propagation",
      "steps": [
        "Hidden window preload/script invokes IPC bindings (`window.speechAPI.sendTranscript` / `sendError`).",
        "Main process receives `web-speech-transcript` or `web-speech-error` event.",
        "Lookup finds associated `WebSpeechSTT` instance using `event.sender.id` and emits 'transcript' or 'error' events."
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      "electron (BrowserWindow, ipcMain)",
      "events (EventEmitter)",
      "path"
    ],
    "callers": [
      "Inferred usage from application audio/STT pipeline manager (caller context not directly provided in file target, but implied by STT interface methods)."
    ]
  },
  "findings": [
    {
      "id": "WSS-01",
      "severity": "LOW",
      "title": "Use of Data URLs with dynamic string interpolation for HTML/JS content in BrowserWindow",
      "evidence": "electron/audio/WebSpeechSTT.ts:114",
      "impact": "Embedding unescaped variables (e.g., `this.languageCode`) directly into dynamically generated script tags inside data URLs can present injection risks if variables are untrusted.",
      "recommendation": "Ensure `this.languageCode` or any future dynamic settings passed into the template literal are strictly validated against an allowed whitelist of language codes.",
      "confidence": "MEDIUM"
    }
  ],
  "positive_controls": [
    "Hidden BrowserWindow instances are configured with `nodeIntegration: false` and `contextIsolation: true`.",
    "Instance cleanup properly deletes content IDs from the global tracking map and safely closes/destroys the hidden window."
  ],
  "unresolved_questions": [
    "Are there any validation checks on `lang` passed into `setRecognitionLanguage` prior to template injection?"
  ],
  "validation_not_run": true,
  "reviewed_line_ranges": [
    [
      1,
      137
    ]
  ],
  "limitations": "Review is restricted to static analysis of the target file WebSpeechSTT.ts and provided context snippets. No dynamic execution or runtime tests were performed."
}
