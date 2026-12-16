# AI semantic review: electron/audio/LocalWhisperSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:02:16.612989+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: d4f260bc63965bbb332dc75f8fdf0d3863fa5e7c1a3e32afc60cc15facb3c261
- Bytes: 32963
- Lines: 707

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed LocalWhisperSTT.ts, an Electron-based local Speech-to-Text provider supporting Whisper, Distil-Whisper, and Moonshine models via worker threads. The implementation features a dual-channel architecture, energy-based VAD streaming loop with adaptive backoff, and LocalAgreement-2 prefix stabilization.",
  "responsibilities": [
    "Manage local STT worker thread lifecycle (spawn, ready state, queue flushing, graceful teardown)",
    "Process audio chunks, perform resampling, and drive Voice Activity Detection (VAD)",
    "Run adaptive streaming and final transcription inference loops via IPC",
    "Track and report latency telemetry (p50, p95, p99)",
    "Handle context-biasing prompts and hallucination filtering"
  ],
  "execution_flows": [
    {
      "flow_name": "Audio Write & VAD Processing",
      "steps": [
        "Incoming audio chunks are written via write(chunk)",
        "Audio is resampled to float32 16kHz via resampleToF32",
        "VadProcessor pushes samples and yields finalized SpeechSegments or triggers soft-commits",
        "Final segments are dispatched to worker via dispatchFinal()"
      ]
    },
    {
      "flow_name": "Streaming Inference Loop",
      "steps": [
        "Self-chaining setTimeout drives streamingTick() based on model profiles",
        "Peeks open VAD segments; if duration exceeds minAudioMs, posts a streaming transcribe task to the worker",
        "Worker responses are handled via handleStreamingPartial() using LocalAgreement-2 or direct emission"
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      "electron/audio/whisper/audioResampler.ts",
      "electron/audio/whisper/vadProcessor.ts",
      "electron/audio/whisper/hallucinationFilter.ts",
      "electron/audio/whisper/modelManager.ts",
      "electron/audio/whisper/modelPreloader.ts",
      "electron/audio/whisper/inferenceConfig.ts"
    ],
    "callers": [
      "Application audio pipeline / createSTTProvider() instantiations (inferred edge)"
    ]
  },
  "findings": [
    {
      "id": "SEC-01",
      "severity": "LOW",
      "title": "Use of new Function for Dynamic Import",
      "evidence": "electron/audio/LocalWhisperSTT.ts:114",
      "impact": "Dynamic evaluation via new Function can trigger strict Content Security Policy (CSP) violations if evaluated strings are tainted, though here it loads a static module string.",
      "recommendation": "Use standard static imports or dynamic import() expressions directly if supported by the bundler/runtime configuration.",
      "confidence": "MEDIUM"
    },
    {
      "id": "ERR-02",
      "severity": "MEDIUM",
      "title": "Unhandled SettingsManager Require Failure",
      "evidence": "electron/audio/LocalWhisperSTT.ts:133",
      "impact": "Requires '../services/SettingsManager' inline without a try/catch block. If the module path resolves incorrectly or throws during initialization, it could crash the constructor.",
      "recommendation": "Wrap the SettingsManager require block in a try/catch to safely fall back to default language settings.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    "Strict input length truncation and validation on context prompts (PROMPT_MAX_CHARS)",
    "Sanity clamping on latency measurements (LATENCY_MAX_MS)",
    "Robust worker termination timers with unref() to prevent event loop pinning on app exit",
    "Offline-first model caching configuration blocking remote downloads (env.allowRemoteModels = false)"
  ],
  "unresolved_questions": [
    "Are all potential worker error message variants adequately caught and bubbled up without leaving the streaming loop permanently stalled?"
  ],
  "validation_not_run": [
    "No runtime execution or test suite execution was performed."
  ],
  "reviewed_line_ranges": [
    [
      1,
      620
    ]
  ],
  "limitations": [
    "Static code review limited to target file and direct dependencies; runtime behavior and worker thread execution context were not empirically verified."
  ]
}
