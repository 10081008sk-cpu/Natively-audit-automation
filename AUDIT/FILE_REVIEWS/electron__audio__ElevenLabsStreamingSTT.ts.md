# AI semantic review: electron/audio/ElevenLabsStreamingSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T17:44:23.659110+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 689c9127e936f842ee50f7d5a7ef30cd769bc5458b5b6fe5fe510ec46ffd046a
- Bytes: 16334
- Lines: 389

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "The target file 'electron/audio/ElevenLabsStreamingSTT.ts' implements an EventEmitter client wrapper for ElevenLabs Scribe v2 real-time speech-to-text over WebSockets. It handles PCM audio buffering, decimation/downsampling from input sample rates (such as 48kHz) to target rates (16kHz), connection lifecycle management with exponential backoff reconnections capped at 10 attempts, and parses real-time transcript events.",
  "responsibilities": [
    "Manage WebSocket connection lifecycle with ElevenLabs real-time STT endpoint.",
    "Buffer and downsample incoming raw audio chunks (Int16Array) from input sample rates to 16kHz.",
    "Accumulate audio frames up to a threshold (4000 samples / 250ms) before transmission.",
    "Handle reconnection logic with exponential backoff and absolute attempt limits.",
    "Map recognition languages to ISO-639-1 standards and supply metadata parameters."
  ],
  "execution_flows": [
    {
      "flow_name": "Audio Write and Transmission",
      "steps": [
        "External caller invokes `write(chunk: Buffer)` containing PCM samples.",
        "If WebSocket is not open or session is uninitialized, chunk is queued in `this.buffer` (capped at 500 items).",
        "Otherwise, input PCM samples are downsampled from `inputSampleRate` to `targetSampleRate` (16000Hz).",
        "Downsampled samples are pushed to `this.pcmAccumulator`.",
        "When `pcmAccumulatorLen` exceeds `SEND_THRESHOLD_SAMPLES` (4000), combined audio is base64 encoded and sent over WebSocket as an `input_audio_chunk` message."
      ]
    },
    {
      "flow_name": "Session Initialization and Reconnection",
      "steps": [
        "Calling `start()` sets active/reconnect flags and invokes `connect()`.",
        "`connect()` builds the WebSocket URL with parameters (model, sample rate, language code) and applies `streamingStttWsOptions`.",
        "On `open`, connection state updates. On `session_started` message from server, `isSessionReady` becomes true, flushing any buffered audio.",
        "If socket closes unexpectedly, `scheduleReconnect()` calculates exponential backoff delay up to `RECONNECT_MAX_ATTEMPTS` (10)."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "dependency_name": "events",
      "relationship": "Extends EventEmitter to emit transcript and error events."
    },
    {
      "dependency_name": "ws",
      "relationship": "WebSocket client library for real-time communication."
    },
    {
      "dependency_name": "../config/languages",
      "relationship": "Provides `RECOGNITION_LANGUAGES` lookup mapping."
    },
    {
      "dependency_name": "./dnsHelpers",
      "relationship": "Provides `streamingStttWsOptions` for DNS lookup configuration and handshake timeouts (verified edge)."
    }
  ],
  "findings": [
    {
      "id": "EL-01",
      "severity": "LOW",
      "title": "Unbounded Reconnect Counter Reset Vulnerability on Flapping Connections",
      "evidence": "electron/audio/ElevenLabsStreamingSTT.ts:109",
      "impact": "If an orchestration layer repeatedly calls start() after hitting max reconnect attempts, the reconnect counter resets, potentially permitting infinite reconnection loops during sustained outages.",
      "recommendation": "Track cumulative reconnection attempts across start/stop cycles or implement a cooldown period after hitting RECONNECT_MAX_ATTEMPTS.",
      "confidence": "MEDIUM"
    }
  ],
  "positive_controls": [
    {
      "control_name": "Reconnect Attempt Caps",
      "description": "RECONNECT_MAX_ATTEMPTS is capped at 10 to prevent indefinite open-loop connection storms against ElevenLabs."
    },
    {
      "control_name": "IPv4-Only DNS and Handshake Timeouts",
      "description": "Utilizes streamingStttWsOptions from dnsHelpers.ts to enforce a 15-second handshake timeout and avoid IPv4/IPv6 dual-stack resolution failures."
    },
    {
      "control_name": "Buffer Size Cap",
      "description": "Incoming audio buffers are limited to a maximum of 500 chunks, dropping oldest elements to prevent memory exhaustion."
    }
  ],
  "unresolved_questions": [
    "Are there external orchestrators that automatically call start() upon receiving an error event, which could bypass the intended max reconnection limit?"
  ],
  "validation_not_run": true,
  "reviewed_line_ranges": [
    [
      1,
      385
    ]
  ],
  "limitations": "Static code review limited to the provided file and direct dependency references; runtime network conditions and third-party WebSocket behavior were not verified dynamically."
}
