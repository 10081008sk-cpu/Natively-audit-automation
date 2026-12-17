# AI semantic review: docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T09:55:25.854944+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: f0837e75f3e2cc7093b49501f46dc7d8d5a4b96002df21e0adce1c4386d5401b
- Bytes: 14072
- Lines: 272

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed documentation file docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md at commit e28476ffbeb21698f44a8eaa726e90ba803cc84d. The file outlines runtime execution paths, module surface mappings, storage policies, and trigger surfaces for screenshot capture, OCR processing, and LLM multimodal dispatch within an Electron application.",
  "responsibilities": [
    "Trace runtime paths from UI interactions through Electron main process to LLM providers",
    "Document module surface relationships, helper functions, and file roles",
    "Detail storage mechanics, lifecycle rules, and FIFO queuing of screenshots",
    "Highlight architectural gaps (such as dynamic screen actions bypassing OCR processing)"
  ],
  "execution_flows": [
    {
      "flow_name": "Path A — Manual screenshot, then attach to chat",
      "entry_point": "src/hooks/useShortcuts.ts:65 ⌘+H",
      "steps": [
        "src/components/NativelyInterface.tsx:2575",
        "handlers.takeScreenshot() via NativelyInterface.tsx:2493",
        "window.electronAPI.takeScreenshot() via preload.ts:397",
        "ipcMain.invoke 'take-screenshot' via ipcHandlers.ts:266",
        "appState.takeScreenshot() via main.ts:3346",
        "screenshotHelper.takeScreenshot(display) via ScreenshotHelper.ts:604",
        "captureWithDesktopCapturer via ScreenshotHelper.ts:437",
        "screenshotQueue.push(path) and appState.getImagePreview(path)"
      ]
    },
    {
      "flow_name": "Path B — Selective screenshot via cropper",
      "entry_point": "src/hooks/useShortcuts.ts ⌘+Shift+H",
      "steps": [
        "handlers.takeSelectiveScreenshot() via NativelyInterface.tsx:2505",
        "window.electronAPI.takeSelectiveScreenshot() via preload.ts:398",
        "ipcMain.invoke 'take-selective-screenshot' via ipcHandlers.ts:277",
        "cropperWindowHelper.captureSelection() via CropperWindowHelper.ts",
        "screenshotHelper.takeSelectiveScreenshot(rect) via ScreenshotHelper.ts:666"
      ]
    },
    {
      "flow_name": "Path D — What should I say with attached screenshot (OCR pipeline)",
      "entry_point": "NativelyInterface.tsx:1499 handleWhatToSay()",
      "steps": [
        "window.electronAPI.generateWhatToSay via preload.ts:781",
        "ipcMain.invoke 'generate-what-to-say' via ipcHandlers.ts:2528",
        "validateImagePath and screenContextService.captureScreenFromPath",
        "Tesseract.recognize via ScreenContextService.ts:122",
        "intelligenceManager.runWhatShouldISay via IntelligenceManager.ts:149",
        "engine.runWhatShouldISay via IntelligenceEngine.ts:506",
        "whatToAnswerLLM.generateStream via WhatToAnswerLLM.ts:40-205"
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md",
      "callee": "electron/llm/ProviderRouter.ts",
      "relationship": "References routeLLMProviders and assertProviderDataScopes functions",
      "verified": true
    },
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md",
      "callee": "electron/ScreenshotHelper.ts",
      "relationship": "References assertScreenRecordingPermission and isMultiDisplaySelection functions",
      "verified": true
    },
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md",
      "callee": "electron/llm/TemporalContextBuilder.ts",
      "relationship": "References buildTemporalContext function",
      "verified": true
    },
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md",
      "callee": "electron/llm/IntentClassifier.ts",
      "relationship": "References classifyIntent function",
      "verified": true
    }
  ],
  "findings": [],
  "positive_controls": [
    "Clear end-to-end tracing of user interactions across renderer, preload, IPC handlers, main state, and backend helpers.",
    "Explicit identification of architectural gaps (e.g., Path G dynamic screen action missing OCR integration).",
    "Rigorous documentation of storage policies and directory paths for screenshots."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime environment tests or execution validation performed."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-272",
      "model_ranges": [
        [
          1,
          272
        ]
      ]
    }
  ],
  "limitations": [
    "Review is limited to static analysis of documentation file docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md and provided dependency context."
  ]
}
