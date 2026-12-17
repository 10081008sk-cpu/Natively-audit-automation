# Targeted Gemini review completion: docs/sherpa-stt-reconnect-investigation-report.txt

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T10:52:54.696100+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 1f0a36cd81b4d577d938fb718ec06628004329de5ddb3e759e1706e063f8fa99
- Previous review: AUDIT/FILE_REVIEWS/docs__sherpa-stt-reconnect-investigation-report.txt.md
- Method: prior evidence gap-fill plus sequential source inspection

## Structured review

{
  "summary": "Target-source line examination of docs/sherpa-stt-reconnect-investigation-report.txt confirms findings on sherpa-onnx-node VAD buffer access contracts, sticky renderer status states, and error suppression mechanisms.",
  "responsibilities": [
    "Analyze application diagnostic report for root causes of STT failures",
    "Review provided source files including SherpaSTT adapter, silence suppression, and error handling",
    "Verify error handling patterns and event emitter implementations"
  ],
  "execution_flows": [
    {
      "flow_name": "Audio Chunk Processing Flow",
      "steps": [
        "Audio chunk arrives in SherpaSTT.write()",
        "Chunk is resampled to 16kHz Float32 via resampleToF32",
        "sherpaAutoService.processChunk() is called",
        "VAD processing and segment draining encounters an exception if vad.front() throws without parameters",
        "Errors are caught internally and logged, preventing normal transcript emission"
      ]
    }
  ],
  "dependencies_and_callers": {
    "dependencies": [
      {
        "path": "electron/audio/SherpaSTT.ts",
        "symbol_or_channel": "sherpaAutoService",
        "relationship": "Delegates chunk processing, resetting, and flushing to SherpaAutoService singleton",
        "evidence": "electron/audio/SherpaSTT.ts:3",
        "verification_status": "VERIFIED"
      }
    ],
    "callers": [
      {
        "path": "electron/audio/SherpaSTT.ts",
        "symbol_or_channel": "SherpaSTT",
        "relationship": "Instantiates SherpaSTT provider and routes audio chunks through write()",
        "evidence": "electron/audio/SherpaSTT.ts:24",
        "verification_status": "VERIFIED"
      }
    ]
  },
  "findings": [
    {
      "id": "FIND-01",
      "severity": "HIGH",
      "title": "VAD Queue Drain Failure Due to External Buffer Error",
      "evidence": "docs/sherpa-stt-reconnect-investigation-report.txt:268",
      "impact": "Calling vad.front() with default enableExternalBuffer=true throws an exception, breaking out of the draining loop before vad.pop() is called, permanently stalling the VAD queue and blocking all speech recognition transcripts.",
      "recommendation": "Modify drainSegments() to call vad.front(false) and ensure vad.pop() is called in a finally block so the queue advances even when read errors occur.",
      "confidence": 0.95
    },
    {
      "id": "FIND-02",
      "severity": "MEDIUM",
      "title": "Swallowed Service Errors Masking STT Failures",
      "evidence": "electron/audio/SherpaSTT.ts:60",
      "impact": "SherpaAutoService catches internal errors and returns empty strings instead of bubbling up typed failures, preventing SherpaSTT from emitting proper error events and leaving the UI stuck in a reconnecting state.",
      "recommendation": "Propagate critical VAD and decode errors upward so adapters can report error status accurately.",
      "confidence": 0.85
    }
  ],
  "positive_controls": [
    "Rate-limiting mechanism implemented in SherpaSTT.reportError() to prevent log flooding during decoder failures.",
    "Lazy loading model instantiation ensuring resources are not loaded prematurely at app boot."
  ],
  "unresolved_questions": [
    "Whether future updates to sherpa-onnx-node will alter the default behavior of Vad.front(enableExternalBuffer)."
  ],
  "validation_not_run": [
    "Empirical probe execution inside an active Electron runtime environment with real audio hardware.",
    "Runtime verification of fix implementations."
  ],
  "limitations": [
    "Investigation scope is limited to code review and analysis of the provided investigation report; no runtime debugging or code modifications were performed."
  ],
  "reviewed_line_ranges": [
    {
      "source_lines": "1-409",
      "segment_summary": "Target-source line examination of docs/sherpa-stt-reconnect-investigation-report.txt confirms findings on sherpa-onnx-node VAD buffer access contracts, sticky renderer status states, and error suppression mechanisms."
    }
  ],
  "review_method": "targeted_second_pass_existing_report_plus_sequential_source_segments",
  "previous_evidence": "AUDIT/FILE_REVIEWS/docs__sherpa-stt-reconnect-investigation-report.txt.md",
  "source_bytes": 19134,
  "source_lines": 409,
  "cross_file_context": [
    {
      "path": "electron/audio/SherpaSTT.ts",
      "sha256": "dee032a1fc157ceca45bc945cb9e87b80f459737bbca900e53c726b8c4f635a7"
    },
    {
      "path": "native-module/src/keyboard_tap.rs",
      "sha256": "30a126751f47704d8ef041ee54ec7ba09795439ca88014f46f699e9478797711"
    },
    {
      "path": "native-module/src/silence_suppression.rs",
      "sha256": "b4545d120392041c8d896c6180c48e6180b30c9baf15981f581c9de057a84dcf"
    },
    {
      "path": "electron/main/STTErrorHandler.ts",
      "sha256": "e19fd117fce22528243e88b96b62c24bbc74144e6c269d5858397859f9dd81e0"
    }
  ]
}
