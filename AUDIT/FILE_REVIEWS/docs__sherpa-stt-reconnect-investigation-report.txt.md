# AI semantic review: docs/sherpa-stt-reconnect-investigation-report.txt

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T09:51:46.583219+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 1f0a36cd81b4d577d938fb718ec06628004329de5ddb3e759e1706e063f8fa99
- Bytes: 19134
- Lines: 409

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the investigation report detailing the root cause of the perceived infinite reconnection loop in Sherpa STT within the Electron application. The report confirms that SherpaSTT contains no retry or reconnect logic; instead, the issue is caused by a VAD decoder bug in SherpaAutoService where calling `vad.front()` with default parameters throws 'External buffers are not allowed', causing the VAD queue to never drain and preventing transcript generation. This is compounded by a sticky renderer state and swallowed service errors.",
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
  "dependencies_and_callers": [
    {
      "caller": "electron/main.ts",
      "target": "electron/audio/SherpaSTT.ts",
      "relationship": "Instantiates SherpaSTT provider and routes audio chunks through write()"
    },
    {
      "caller": "electron/audio/SherpaSTT.ts",
      "target": "src/main/services/SherpaAutoService.ts",
      "relationship": "Delegates chunk processing, resetting, and flushing to SherpaAutoService singleton"
    }
  ],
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
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-409",
      "model_ranges": [
        [
          1,
          409
        ]
      ]
    }
  ],
  "limitations": [
    "Investigation scope is limited to code review and analysis of the provided investigation report; no runtime debugging or code modifications were performed."
  ]
}
