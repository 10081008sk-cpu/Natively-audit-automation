# AI semantic review: electron/services/CalendarManager.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T21:34:26.306472+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 341c2617744b68c106c0979560d040358561729a084e1c07654753e074d29fb9
- Bytes: 19098
- Lines: 493

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed CalendarManager.ts, which implements Google Calendar authentication via local loopback redirect, token storage using Electron safeStorage, token refresh and exchange via the Natively API proxy, event fetching with custom filtering rules, and meeting reminders with notifications.",
  "responsibilities": [
    "Manage Google Calendar OAuth flow via a local HTTP loopback server on port 11111.",
    "Securely persist, load, and clear encrypted OAuth tokens via Electron's safeStorage API.",
    "Communicate with the Natively API proxy service to exchange authorization codes and refresh tokens.",
    "Fetch and filter upcoming primary calendar events within a 7-day window.",
    "Schedule and trigger meeting reminder notifications and manage app state updates."
  ],
  "execution_flows": [
    "startAuthFlow: Launches a local HTTP server on port 11111, opens browser to Google OAuth consent page, handles authorization callback, exchanges code for tokens via exchangeCodeForToken, and closes server.",
    "exchangeCodeForToken / refreshAccessToken: Communicates with Natively backend proxy endpoints (/api/calendar/exchange and /api/calendar/refresh) using fetch with timeouts.",
    "getUpcomingEvents: Validates token expiration, refreshes token if needed, fetches primary calendar events via Google Calendar API, filters and maps them, and schedules reminders.",
    "saveTokens / loadTokens: Encrypts/decrypts JSON token structures utilizing Electron's safeStorage module and writes atomically using temporary files."
  ],
  "dependencies_and_callers": [
    {
      "type": "dependency",
      "target": "electron",
      "nature": "Built-in module (app, safeStorage, shell, net)"
    },
    {
      "type": "dependency",
      "target": "http",
      "nature": "Node.js core module for loopback auth server"
    },
    {
      "type": "dependency",
      "target": "url / fs / path / events",
      "nature": "Node.js standard library modules"
    }
  ],
  "findings": [
    {
      "id": "CM-01",
      "severity": "LOW",
      "title": "Hardcoded Loopback Port May Fail on Conflict",
      "evidence": "electron/services/CalendarManager.ts:16",
      "impact": "If port 11111 is already in use by another application or instance, startAuthFlow will fail on server.listen with an EADDRINUSE error, blocking the auth flow.",
      "recommendation": "Allow dynamic port binding or handle EADDRINUSE gracefully by trying alternative ports or informing the user.",
      "confidence": "HIGH"
    },
    {
      "id": "CM-02",
      "severity": "LOW",
      "title": "Insecure Error Handling in Token Exchange JSON Parsing",
      "evidence": "electron/services/CalendarManager.ts:160",
      "impact": "If the error response body from the proxy is not valid JSON, .json().catch(() => ({} as any)) handles it, but type assertions might hide parsing anomalies. However, fallback is safe.",
      "recommendation": "Ensure response parsing explicitly handles non-JSON content safely without broad type assertions.",
      "confidence": "MEDIUM"
    }
  ],
  "positive_controls": [
    "Google Client Secret is intentionally excluded from the desktop application and proxied via natively-api.",
    "Tokens are encrypted using Electron's safeStorage API before being written to disk.",
    "Atomic file write operations are used for token persistence via temporary files (.tmp and fs.renameSync).",
    "Timeouts are enforced on HTTP requests (AbortSignal.timeout(15_000)) and auth flow session (5 minutes) to prevent resource leaks."
  ],
  "unresolved_questions": [
    "Are there global singletons or event listeners registered elsewhere that could lead to multiple concurrent local servers if startAuthFlow is called repeatedly before settling?"
  ],
  "validation_not_run": [
    "Dynamic runtime tests against Google OAuth backend or Natively API proxy.",
    "Verification of safeStorage availability across target desktop platforms (macOS, Windows, Linux)."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-493",
      "model_ranges": [
        [
          1,
          493
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review of CalendarManager.ts segment only; runtime behavior and external API behaviors were inferred."
  ]
}
