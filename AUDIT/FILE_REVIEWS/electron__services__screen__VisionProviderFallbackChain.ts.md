# AI semantic review: electron/services/screen/VisionProviderFallbackChain.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T00:21:45.799395+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 66da4893116affc272e0036f36a16aac12f15dd0f33864673d9dd87f7dbea4d7
- Bytes: 14309
- Lines: 371

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the VisionProviderFallbackChain.ts module (commit e28476ffbeb21698f44a8eaa726e90ba803cc84d), which implements the vision-first fallback chain routing logic for Natively. The module iterates through configured vision providers in order, enforces hard per-provider timeouts using AbortController, respects scope and privacy modes (e.g., local-only restrictions for private_vision), applies sharp optimization hints, and emits redacted telemetry events without leaking sensitive prompt text or image assets.",
  "responsibilities": [
    "Execute configured vision providers in a safe, sequenced priority order.",
    "Enforce per-provider and total-deadline timeout constraints using AbortController signals.",
    "Enforce data scope and privacy constraints (skipping non-local providers during private_vision mode).",
    "Integrate with the ImageOptimizer service to prep image payloads per provider hint.",
    "Emit secure, redacted telemetry events for tracking success, skips, fallbacks, and classified error states."
  ],
  "execution_flows": [
    {
      "flow_name": "runVisionFallback",
      "entry_point": "runVisionFallback(params: RunFallbackParams)",
      "steps": [
        "Check existence of source image path using fs.stat.",
        "Iterate over provided VisionProviderConfig elements in sequence.",
        "Validate configuration status, vision support, screenshot scope permissions, and privacy mode restrictions (private_vision).",
        "Optimize the source image for the provider hint via ImageOptimizer.",
        "Invoke provider.invoke with an AbortController signal bound to the per-provider timeout.",
        "Return immediately on the first non-empty string response.",
        "On failures or empty responses, classify errors into safe buckets, log telemetry, and continue to the next provider in the chain."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "module": "electron/services/screen/ImageOptimizer.ts",
      "relationship": "Direct dependency for image resizing, format encoding, and payload capping."
    },
    {
      "module": "electron/services/screen/ScreenUnderstandingService.ts",
      "relationship": "Primary caller orchestrating screen understanding requests."
    },
    {
      "module": "electron/services/__tests__/VisionProviderFallbackChain.test.mjs",
      "relationship": "Unit tests verifying fallback execution order, timeouts, and redaction."
    }
  ],
  "findings": [],
  "positive_controls": [
    {
      "category": "Privacy & Data Protection",
      "description": "Telemetry event payloads are explicitly checked and scrubbed; tests verify that prompt strings, file paths, and base64 payloads never leak into telemetry events."
    },
    {
      "category": "Resource Management & Resilience",
      "description": "Per-provider execution is governed by AbortController timeouts and explicit cleanup handlers to avoid hanging sockets or orphaned processes."
    },
    {
      "category": "Error Handling",
      "description": "Granular error classification maps raw exception strings into safe error classes (timeout, rate_limited, auth_error, network, provider_error, no_vision, invalid_payload, unknown)."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "Dynamic runtime execution with live API keys and real multimodal providers (OpenAI, Claude, Gemini, Ollama)."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-371",
      "model_ranges": [
        [
          1,
          371
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review limited to the provided file segment and direct dependency interfaces. Does not cover runtime behavior of injected provider invoke callbacks."
  ]
}
