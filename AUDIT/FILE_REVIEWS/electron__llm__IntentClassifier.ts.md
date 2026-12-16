# AI semantic review: electron/llm/IntentClassifier.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:24:55.432384+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 83858cf66f49d8582c49f572bca43a8fb286751514f2b6fd54d276f771e22caf
- Bytes: 12156
- Lines: 306

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Review of electron/llm/IntentClassifier.ts reveals a lightweight, two-tier intent classification engine combining an initial regex fast-path with a zero-shot local Small Language Model (SLM) fallback using '@huggingface/transformers' (Xenova/mobilebert-uncased-mnli) and a context-aware heuristic fallback. The module provides structured answer shapes for downstream answer generation in an Electron application context.",
  "responsibilities": [
    "Define conversation intent categories and answer shape guiding prompts",
    "Provide a fast-path regex intent detector for low-latency pattern matching",
    "Manage lazy-loading and inference for a zero-shot local HuggingFace transformers model",
    "Implement context-aware heuristic classification fallback based on recent transcripts and turn counts",
    "Expose public API functions for intent classification, answer shape guidance, and background model pre-warming"
  ],
  "execution_flows": [
    {
      "flow_name": "classifyIntent",
      "steps": [
        "Check if lastInterviewerTurn is provided and attempt regex-based fast-path matching (detectIntentByPattern)",
        "If regex matches, immediately return the corresponding IntentResult",
        "If regex does not match and input length > 5, invoke ZeroShotClassifier to perform local SLM zero-shot classification",
        "If SLM confidence meets or exceeds SLM_CONFIDENCE_THRESHOLD, map top label to intent and return IntentResult",
        "If neither regex nor SLM returns a result, fall back to context-based heuristic (detectIntentByContext)"
      ]
    },
    {
      "flow_name": "ZeroShotClassifier.ensureLoaded",
      "steps": [
        "Check if pipeline instance is already loaded or if previous load failed",
        "AWAIT existing loadingPromise if in flight",
        "Dynamically import '@huggingface/transformers' via Function wrapper to bypass static ESM requirements",
        "Configure environment parameters based on app packaging state (app.isPackaged vs dev mode cache paths)",
        "Instantiate zero-shot classification pipeline using 'Xenova/mobilebert-uncased-mnli'",
        "Handle catch blocks gracefully, logging warnings and marking loadFailed = true on failure"
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      "path",
      "electron (app)"
    ],
    "verified_callers": [
      "electron/IntelligenceEngine.ts",
      "electron/live-interview/LanguageRouter.ts"
    ]
  },
  "findings": [],
  "positive_controls": [
    "Graceful degradation: Falls back from regex -> zero-shot SLM -> context heuristics cleanly",
    "Error isolation: Catch blocks around model loading and classification prevent crashes, defaulting gracefully to null or fallback intents",
    "Dynamic import circumvention: Uses `new Function(\"return import('@huggingface/transformers')\")()` to prevent TypeScript from compiling ESM-only dynamic imports into CommonJS `require()` calls",
    "Environment-aware model paths: Distinguishes between production packaged resource paths and development cache directories"
  ],
  "unresolved_questions": [
    "Are there comprehensive unit or integration tests specifically targeting IntentClassifier edge cases under mock model states?"
  ],
  "validation_not_run": [
    "Live execution of zero-shot model inference in a running Electron environment",
    "Performance benchmarking of regex vs SLM classification latency"
  ],
  "reviewed_line_ranges": [
    [
      1,
      318
    ]
  ],
  "limitations": "Review is based on static source code analysis of the provided file and direct caller context. Runtime behavior, model weights download integrity, and underlying hardware execution constraints were not validated."
}
