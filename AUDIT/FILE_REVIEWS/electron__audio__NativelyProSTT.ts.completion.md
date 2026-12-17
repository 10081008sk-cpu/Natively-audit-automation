# Targeted Gemini review completion: electron/audio/NativelyProSTT.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T11:36:27.320032+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 82b7903c8b64831fb62b52567ecf22c437121b157af11fc67caa5f10e7aa1b8d
- Previous review: AUDIT/FILE_REVIEWS/electron__audio__NativelyProSTT.ts.md
- Method: prior evidence gap-fill plus sequential source inspection

## Structured review

{
  "summary": "Verified the NativelyProSTT TypeScript class implementation which establishes and maintains a robust real-time WebSocket connection for streaming audio transcription to the Natively service backend. The file includes concurrency staggering per API key, memory-bounded chunk buffering during outages, precise closure guard patterns to prevent race conditions on stale sockets, custom IPv4-only DNS options, exponential backoff with jitter for reconnections, and explicit handling of server status frames and trial tokens.",
  "responsibilities": [
    "Manage WebSocket connection lifecycle to wss://api.natively.software/v1/transcribe",
    "Send authentication and configuration handshake frames containing sample rates, language options, channel specifications, and API keys or trial tokens",
    "Buffer audio chunks safely during network disconnections up to a hard cap (500 chunks) with overflow reporting",
    "Parse incoming server messages for transcription results, language auto-detection, and fatal/non-fatal error conditions",
    "Execute clean upstream disposal using guard closures and listener removal to prevent event mutations from stale sockets"
  ],
  "execution_flows": [
    {
      "flow_name": "Initialization and Start",
      "steps": [
        "Instantiate NativelyProSTT with an API key and channel ('system' or 'mic')",
        "Invoke start() which sets isActive=true, resets reconnect attempts, and calls connect()",
        "connect() checks connection staggering slot reservations per API key to prevent concurrent collision spikes",
        "Establishes a WebSocket connection using options provided by streamingStttWsOptions()",
        "On 'open', builds and sends the auth/config handshake JSON frame"
      ]
    },
    {
      "flow_name": "Audio Writing and Buffering",
      "steps": [
        "Caller passes audio chunks via write(chunk)",
        "If the WebSocket is not fully connected, chunks are pushed into an internal Buffer array",
        "If the buffer exceeds BUFFER_MAX_CHUNKS (500), the oldest chunk is shifted out, dropping metrics and emitting 'buffer-overflow'",
        "When connected, chunks are sent directly via ws.send(chunk)"
      ]
    },
    {
      "flow_name": "Message Handling & Reconnection",
      "steps": [
        "Server messages are parsed in ws.on('message')",
        "If status === 'connected', starts a stability timer, resets reconnection attempts after stability, and flushes the buffer",
        "If language_detected is received, updates BCP-47 state and triggers an intentional reconnect",
        "On close or error, scheduleReconnect() calculates backoff delays with jitter or fixed delays for DNS errors"
      ]
    }
  ],
  "dependencies_and_callers": {
    "dependencies": [
      {
        "path": "ws",
        "symbol_or_channel": "WebSocket",
        "relationship": "External WebSocket library used for streaming audio transport",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:2",
          "line": 2
        },
        "verification_status": "VERIFIED"
      },
      {
        "path": "electron/audio/dnsHelpers.ts",
        "symbol_or_channel": "streamingStttWsOptions",
        "relationship": "Imports streamingStttWsOptions for custom IPv4 resolution and handshake timeouts",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:5",
          "line": 5
        },
        "verification_status": "VERIFIED"
      },
      {
        "path": "electron/config/languages.ts",
        "symbol_or_channel": "RECOGNITION_LANGUAGES",
        "relationship": "Imports RECOGNITION_LANGUAGES and EnglishVariant configurations",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:3",
          "line": 3
        },
        "verification_status": "VERIFIED"
      },
      {
        "path": "electron/config/constants.ts",
        "symbol_or_channel": "TRIAL_SENTINEL_KEY",
        "relationship": "Imports TRIAL_SENTINEL_KEY for free trial handling",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:4",
          "line": 4
        },
        "verification_status": "VERIFIED"
      },
      {
        "path": "electron/services/CredentialsManager.ts",
        "symbol_or_channel": "CredentialsManager",
        "relationship": "Conditionally required at runtime when using trial sentinel keys to retrieve trial tokens",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:326",
          "line": 326
        },
        "verification_status": "VERIFIED"
      }
    ],
    "callers": [
      {
        "path": "electron/audio/dnsHelpers.ts",
        "symbol_or_channel": "streamingStttWsOptions",
        "relationship": "Invoked to construct WebSocket options",
        "evidence": {
          "path": "electron/audio/NativelyProSTT.ts:289",
          "line": 289
        },
        "verification_status": "VERIFIED"
      }
    ]
  },
  "findings": [],
  "positive_controls": [
    {
      "category": "Concurrency Control",
      "description": "Utilizes static slot reservation per API key (nextSlotByKey and SLOT_INTERVAL_MS) to stagger concurrent connections and avoid server-side collision spikes."
    },
    {
      "category": "Memory Management",
      "description": "Implements a strict upper bound on the internal audio buffer (BUFFER_MAX_CHUNKS = 500), dropping oldest chunks to protect against unbounded memory growth during long outages."
    },
    {
      "category": "Stale Event Prevention",
      "description": "Employs closure guard checks (`ws === this.ws`) across all asynchronous event listeners and strips all listeners via `removeAllListeners()` during upstream cleanup to prevent race conditions from lingering sockets."
    },
    {
      "category": "Network Resilience",
      "description": "Uses specialized DNS resolution options via `streamingStttWsOptions` and handles DNS lookup failures (`ENOTFOUND`, `EAI_AGAIN`) with fixed retries instead of burning exponential backoff counters."
    },
    {
      "category": "Error Circuit Breaking",
      "description": "Terminates active reconnection loops upon encountering fatal authentication or quota errors (`auth_timeout`, `invalid_key_format`, `trial_expired`, `transcription_quota_exceeded`)."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime environment tests, mock WebSocket server tests, or application-wide integration flows were executed."
  ],
  "limitations": [
    "Static code review performed solely on the provided target file and direct dependencies without runtime execution or dynamic tracing."
  ],
  "reviewed_line_ranges": [
    {
      "source_lines": "1-519",
      "segment_summary": "Verified the NativelyProSTT TypeScript class implementation which establishes and maintains a robust real-time WebSocket connection for streaming audio transcription to the Natively service backend. The file includes concurrency staggering per API key, memory-bounded chunk buffering during outages, precise closure guard patterns to prevent race conditions on stale sockets, custom IPv4-only DNS options, exponential backoff with jitter for reconnections, and explicit handling of server status frames and trial tokens."
    }
  ],
  "review_method": "targeted_second_pass_existing_report_plus_sequential_source_segments",
  "previous_evidence": "AUDIT/FILE_REVIEWS/electron__audio__NativelyProSTT.ts.md",
  "source_bytes": 26484,
  "source_lines": 519,
  "cross_file_context": [
    {
      "path": "electron/audio/../config/languages.ts",
      "sha256": "97074a58536816bf0784535bea806fb784a51d0dec3dbd5f78092ba7b5119fd3"
    },
    {
      "path": "electron/audio/../config/constants.ts",
      "sha256": "99b9df5e91d8230b6f9c3b60d59e3522db7ba60952495a83c7a1f8953523dbd8"
    },
    {
      "path": "electron/audio/dnsHelpers.ts",
      "sha256": "caba58f29f9116a3a820031c37fdadc22f4dc6c22750923bc16d25df911d61de"
    },
    {
      "path": "electron/audio/../services/CredentialsManager.ts",
      "sha256": "e1be9099ab66f368819410b359f67af0edb7fa21b8393915e71994d59d34c60c"
    },
    {
      "path": "electron/services/phoneMirrorClient.ts",
      "sha256": "872e261b7cb8fdaea9240754280f757907e49b60a2f3abb4b81e786e9363a994"
    },
    {
      "path": "src/components/NativelyInterface.tsx",
      "sha256": "24387f4d47f462ee5c319f72371a7f9e39b4d478728f8f5ea11e35c2608f3643"
    },
    {
      "path": "src/premium/index.tsx",
      "sha256": "180e32a532370ea3911ebdaec90289fbbe3a8ba00d992bcec0a397264fc9f7a6"
    },
    {
      "path": "electron/main/STTErrorHandler.ts",
      "sha256": "e19fd117fce22528243e88b96b62c24bbc74144e6c269d5858397859f9dd81e0"
    }
  ]
}
