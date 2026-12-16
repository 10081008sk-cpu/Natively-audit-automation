# AI semantic review: electron/audio/SherpaSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:04:22.966011+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: dee032a1fc157ceca45bc945cb9e87b80f459737bbca900e53c726b8c4f635a7
- Bytes: 3712
- Lines: 130

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "The target file 'electron/audio/SherpaSTT.ts' implements an EventEmitter adapter class wrapping the shared 'SherpaAutoService' singleton for local offline speech-to-text processing using Sherpa-ONNX. It ingests raw Int16LE PCM audio chunks, resamples them to 16 kHz Float32 using local utility functions, and dispatches them to VAD and recognition pipelines. A code review of this adapter and its surrounding context confirms it acts cleanly as an event emitter wrapper, though dependency contexts point to critical upstream exception handling flaws in underlying services (such as unhandled buffer access exceptions in VAD segment draining).",
  "responsibilities": [
    "Manage STT lifecycle states (start, stop, finalize, notifySpeechEnded) for individual audio channels ('system' or 'mic').",
    "Perform lazy initialization checks against the underlying singleton 'sherpaAutoService' during adapter instantiation.",
    "Resample raw input chunks from arbitrary hardware sample rates to 16kHz Float32 format via audioResampler.",
    "Forward processed audio samples and flush triggers to the shared service layer.",
    "Normalize and emit recognized speech segments as 'transcript' events or rate-limit and bubble errors as 'error' events."
  ],
  "execution_flows": [
    {
      "flow_name": "Initialization Flow",
      "steps": [
        "SherpaSTT constructor is invoked with a channel identifier ('default' or custom).",
        "Calls sherpaAutoService.ensureInitialized() to lazily load the local Whisper int8 model and Silero VAD.",
        "If initialization fails, extracts init error message and throws a terminal Error."
      ]
    },
    {
      "flow_name": "Audio Processing Flow",
      "steps": [
        "Audio capture loop writes raw Int16LE PCM chunks via sherpaStt.write(chunk).",
        "Checks if active and chunk is non-empty; passes chunk and current inputSampleRate to resampleToF32().",
        "Passes the resulting Float32Array to sherpaAutoService.processChunk(samples, channel).",
        "Receives decoded text string back, cleans it, and emits a structured 'transcript' event if non-empty."
      ]
    },
    {
      "flow_name": "Session Termination Flow",
      "steps": [
        "stop(), finalize(), or notifySpeechEnded() invokes internal flush().",
        "Calls sherpaAutoService.flush(channel) to clear any remaining buffered audio segments in the VAD queue.",
        "Emits any resulting transcript fragments and resets channel state via sherpaAutoService.reset(channel)."
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      {
        "path": "electron/audio/whisper/audioResampler.ts",
        "purpose": "Provides resampleToF32() to convert input Buffer Int16LE PCM samples to 16kHz Float32 arrays."
      },
      {
        "path": "src/main/services/SherpaAutoService.ts",
        "purpose": "Singleton service providing offline VAD and Whisper model decoding infrastructure."
      },
      {
        "path": "events",
        "purpose": "Node.js core EventEmitter base class for event dispatching ('transcript', 'error')."
      }
    ],
    "inferred_callers": [
      {
        "path": "electron/main.ts",
        "purpose": "Creates and manages STT provider instances via factory helpers (createSTTProvider)."
      }
    ]
  },
  "findings": [
    {
      "id": "SHERPA-STT-01",
      "severity": "LOW",
      "title": "Unhandled Error Swallowing / Exception Masking in Error Reporter",
      "evidence": "electron/audio/SherpaSTT.ts:114",
      "impact": "If underlying audio processing throws unexpected non-Error values or exceptions that bypass validation, error reporting is rate-limited to once every 5 seconds and may omit deeper diagnostic contexts if listeners are not attached.",
      "recommendation": "Ensure error types are explicitly wrapped with stack traces preserved and check listener counts before suppressing errors.",
      "confidence": "80%"
    },
    {
      "id": "SHERPA-STT-02",
      "severity": "MEDIUM",
      "title": "Upstream VAD Buffer Incompatibility Risks Silent Failure",
      "evidence": "src/main/services/SherpaAutoService.ts:268",
      "impact": "As documented in investigation reports, calling vad.front() with default external buffers throws 'External buffers are not allowed' on specific bindings, which causes upstream queue draining to break and suppresses all transcript outputs.",
      "recommendation": "Ensure upstream service uses vad.front(false) to acquire owned/copied buffers and prevent unhandled native exceptions.",
      "confidence": "95%"
    }
  ],
  "positive_controls": [
    "Lazy model loading ensures models are never loaded eagerly at app boot, protecting startup performance.",
    "Rate-limiting mechanism in reportError prevents log flooding and event spam when processing continuous 20ms audio chunks.",
    "Proper channel isolation separates interviewer ('system') and user ('mic') VAD contexts cleanly."
  ],
  "unresolved_questions": [
    "Are all callers of SherpaSTT guaranteed to handle synchronous exceptions thrown during adapter construction if model files are missing?",
    "Does the upstream renderer correctly clear the sticky 'reconnecting' status state upon successful session connection?"
  ],
  "validation_not_run": [
    "Dynamic runtime execution with physical microphone hardware and ONNX native binaries.",
    "End-to-end integration tests confirming multi-channel audio stream resample and decode accuracy."
  ],
  "reviewed_line_ranges": [
    [
      1,
      125
    ]
  ],
  "limitations": "Static analysis review based strictly on the provided source code snapshot and direct dependencies. Runtime behavior, native library bindings, and environment-specific ONNX runtime behaviors were not dynamically executed."
}
