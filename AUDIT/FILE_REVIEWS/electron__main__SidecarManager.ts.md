# AI semantic review: electron/main/SidecarManager.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:54:19.040078+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: a21ad4926a423e009b80547f17bd662ff5f63a1b4667876ad9f1aeca0a7b99b3
- Bytes: 14221
- Lines: 487

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed SidecarManager.ts implementing Electron utilityProcess supervision, MessagePort IPC channels, health checks, error management, and automatic process restarts.",
  "responsibilities": [
    "Manage lifecycle (spawn, start, stop, restart) of multi-process utility sidecars (STT, Orchestration)",
    "Establish and manage secure/direct IPC channels using Electron MessageChannels",
    "Monitor heartbeats and health checks to detect unresponsive or crashed child processes",
    "Track and broadcast sidecar states and operational telemetry"
  ],
  "execution_flows": [
    "registerSidecar -> stores configurations with default parameters",
    "startSidecar -> validates status, calls forkProcess, waits for ready signal and initializes health checks",
    "forkProcess -> forks utilityProcess, spins up MessageChannelMain, wires port handlers and event listeners",
    "handleSidecarMessage -> routes incoming messages to pending request callbacks or event emitters",
    "handleProcessExit -> handles crashes, detects segfaults, triggers scheduleRestart",
    "scheduleRestart -> applies exponential backoff and re-invokes startSidecar",
    "stopSidecar -> clears timers, closes message ports, kills process via SIGTERM, rejects pending requests"
  ],
  "dependencies_and_callers": [
    {
      "edge_type": "caller",
      "source": "electron/EnterpriseArchitecture.ts",
      "target": "electron/main/SidecarManager.ts",
      "relationship": "Initializes and registers STT and Orchestration sidecars via EnterpriseArchitecture initialization phase"
    }
  ],
  "findings": [
    {
      "id": "SEC-SM-01",
      "severity": "LOW",
      "title": "Unbounded Map Growth in pendingRequests on Timeout or Drop",
      "evidence": "electron/main/SidecarManager.ts:400",
      "impact": "If a request times out or is abandoned without proper cleanup, or if responses arrive out-of-order/malformed, the Map entries can potentially accumulate (though timeouts explicitly delete entries).",
      "recommendation": "Ensure all failure and success code paths cleanly remove the requestId from pendingRequests.",
      "confidence": "MEDIUM"
    },
    {
      "id": "SEC-SM-02",
      "severity": "INFO",
      "title": "Unchecked TypeScript any Types in IPC Payloads",
      "evidence": "electron/main/SidecarManager.ts:25",
      "impact": "Using 'any' for SidecarMessage payload and MessagePort messages bypasses strong type-checking, requiring defensive validation on message contents.",
      "recommendation": "Introduce strict schema validation (e.g., Zod) on messages received over the MessagePort from sidecar processes.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    "Robust automatic restart strategy with exponential backoff and max restart limits",
    "Dedicated direct MessageChannels rather than insecure global IPC channels for utility process communication",
    "Active health check pings and timeouts with forced termination (SIGKILL) on non-responsive processes"
  ],
  "unresolved_questions": [
    "Are child sidecar binaries cryptographically verified or sandboxed beyond standard Electron utilityProcess defaults?"
  ],
  "validation_not_run": [
    "Dynamic runtime tests or process crash injections were not executed."
  ],
  "reviewed_line_ranges": [
    [
      1,
      500
    ]
  ],
  "limitations": [
    "Static code review of SidecarManager.ts and direct context files only. Did not examine the internal implementation of individual sidecar worker entry points."
  ]
}
