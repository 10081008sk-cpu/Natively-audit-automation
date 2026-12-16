# AI semantic review: electron/audio/SonioxStreamingSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:11:35.586712+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: a5b1f3292e5da16c9eee6fc93ef038a5742419cf2b40c5e21dcfa20ad10f5207
- Bytes: 15233
- Lines: 409

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "The target file 'electron/audio/SonioxStreamingSTT.ts' implements a WebSocket-based streaming Speech-to-Text client using the Soniox API. It extends Node's EventEmitter, matching the interface used by GoogleSTT and DeepgramStreamingSTT. The review reveals clean asynchronous state management, proper cleanup of timeouts/intervals, robust WebSocket handshake and reconnect capping logic to prevent infinite request loops, and sound use of DNS options via dnsHelpers.",
  "responsibilities": [
    "Manage WebSocket lifecycle (connect, reconnect with exponential backoff and cap, close, ping keepalive) for Soniox streaming STT.",
    "Buffer and transmit raw PCM audio chunks (linear16, 16-bit LE) to Soniox.",
    "Parse incoming token stream JSON messages and emit structured 'transcript' events with finality and confidence flags.",
    "Support dynamic sample rate, audio channel count, and language hint adjustments with seamless reconnection."
  ],
  "execution_flows": [
    {
      "flow_name": "Initialization and Start",
      "steps": [
        "Instantiate SonioxStreamingSTT with an API key.",
        "Call start() to flag the session as active, enable reconnection, and trigger connect().",
        "connect() initiates a WebSocket connection to SONIOX_WEBSOCKET_URL using options from streamingStttWsOptions().",
        "Upon 'open', send initial JSON configuration (api_key, model, audio_format, sample_rate, num_channels, etc.) and flush any buffered audio chunks."
      ]
    },
    {
      "flow_name": "Audio Ingestion and Buffering",
      "steps": [
        "Call write(chunk) with PCM audio buffers.",
        "If the WebSocket is open and configuration has been sent, send the chunk directly.",
        "Otherwise, push the chunk to an internal buffer (capped at 500 chunks) and lazily trigger connect() if not already connecting."
      ]
    },
    {
      "flow_name": "Message Parsing and Event Emission",
      "steps": [
        "WebSocket 'message' events receive JSON payloads containing tokens.",
        "Server errors or error codes emit an 'error' event.",
        "Valid token arrays are iterated to segregate final text ('is_final') and non-final (interim) text.",
        "Emit 'transcript' events for accumulated final and non-final text."
      ]
    },
    {
      "flow_name": "Reconnection and Teardown",
      "steps": [
        "On unexpected WebSocket 'close' (code != 1000) with reconnect enabled, scheduleReconnect() calculates an exponential backoff delay up to RECONNECT_MAX_DELAY_MS.",
        "If RECONNECT_MAX_ATTEMPTS (10) is reached, disable further reconnects and emit a max attempts exceeded error.",
        "Calling stop() closes the WebSocket, clears keepalive and reconnect timers, and resets state variables."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "dependency_path": "electron/audio/dnsHelpers.ts",
      "relationship": "Imports streamingStttWsOptions to supply IPv4-only lookup and handshake timeout options to the WebSocket constructor."
    },
    {
      "dependency_path": "electron/config/languages.ts",
      "relationship": "Imports RECOGNITION_LANGUAGES to resolve ISO-639-1 language codes from configuration keys."
    },
    {
      "dependency_path": "events",
      "relationship": "Extends the native Node.js EventEmitter class."
    },
    {
      "dependency_path": "ws",
      "relationship": "Imports the 'ws' library for WebSocket communication."
    }
  ],
  "findings": [
    {
      "id": "SONIOX-01",
      "severity": "LOW",
      "title": "Uncaught Exception in WebSocket ping() Keepalive",
      "evidence": "electron/audio/SonioxStreamingSTT.ts:365",
      "impact": "If the WebSocket is in an unstable state when ping() is called, an exception could theoretically escape if not fully caught, though a try/catch block is present. Reviewing line 364-368 shows a try/catch wrapping ws.ping() with empty catch block, which mitigates crash risk.",
      "recommendation": "Ensure minor network anomalies during ping are logged appropriately rather than silently ignored, to assist in diagnostics.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    "Capped reconnection attempts (RECONNECT_MAX_ATTEMPTS = 10) prevent infinite open-loop WebSocket reconnection storms against the Soniox API.",
    "Buffer size limitation (capped at 500 chunks via buffer.shift()) prevents unbounded memory growth during prolonged disconnection states.",
    "Defensive guards against race conditions where stop() is called while a WebSocket handshake is in flight.",
    "Use of ipv4OnlyLookup via dnsHelpers to circumvent macOS dual-stack ENOTFOUND resolution issues.",
    "Robust cleanup of timers (clearTimers, clearKeepAlive) on stop and close events to prevent memory leaks."
  ],
  "unresolved_questions": [
    "Are upper-layer orchestrators properly listening to the emitted 'error' event when max reconnect attempts are exceeded?"
  ],
  "validation_not_run": [
    "No runtime execution or live integration test against the Soniox WebSocket API was performed."
  ],
  "reviewed_line_ranges": [
    [
      1,
      385
    ]
  ],
  "limitations": "Static code analysis based solely on the provided target file and direct dependencies."
}
