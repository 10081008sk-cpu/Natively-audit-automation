# AI semantic review: docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T09:51:49.052485+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: b13f8ad9034e65f3329a1000c0731bc64aa1f28d542a1eea5ca55ab8337b5d6c
- Bytes: 7697
- Lines: 157

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Completed a secure-code and UX audit review of the screen-analysis workflow document (docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md) against NativelyInterface.tsx and ProviderRouter.ts. The review documents 10 significant UI/UX gaps around screen context handling, dynamic action execution, vision fallback silence, and permission handling.",
  "responsibilities": [
    "Verify UX audit claims against target file content and dependency implementation",
    "Identify correctness and security risks related to missing screenshot captures, silent capability drops, and permission routing",
    "Structure findings into actionable JSON format"
  ],
  "execution_flows": [
    {
      "flow_name": "Dynamic Action Screen Analysis Flow",
      "entry_point": "DynamicActionBar / DynamicActionDetector.ts",
      "steps": [
        "User accepts 'Answer from screen' dynamic action chip",
        "NativelyInterface invokes handleWhatToSay with action.promptInstruction",
        "handleWhatToSay runs without invoking screenshot capture, leaving attachedContext empty",
        "IPC handler receives no image paths and fails to query ScreenContextService, resulting in hallucination risk"
      ]
    },
    {
      "flow_name": "Vision Capability Fallback Flow",
      "entry_point": "LLMHelper.streamChat / ProviderRouter",
      "steps": [
        "Request with attached screenshot is dispatched",
        "If active provider (e.g., Ollama or Groq text-only model) lacks vision capability, image bytes are silently dropped",
        "No UI banner or chip warning is displayed to inform the user that visual context was ignored"
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md",
      "callee": "src/components/NativelyInterface.tsx",
      "nature": "verified",
      "description": "Audits UI states, screen status chips, error banners, and action handlers within NativelyInterface.tsx."
    },
    {
      "caller": "docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md",
      "callee": "electron/llm/ProviderRouter.ts",
      "nature": "verified",
      "description": "Audits LLM provider routing capabilities, multimodal routing options, and data scope policies."
    }
  ],
  "findings": [
    {
      "id": "UX-GAP-01",
      "severity": "P0",
      "title": "Dynamic Action 'Answer from screen' Fails to Capture Screen",
      "evidence": "docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md:104",
      "impact": "User accepts 'Answer from screen' expecting visual context, but the prompt executes with empty attachments leading to model hallucination.",
      "recommendation": "When the dynamic action chip is accepted, invoke `take-screenshot` first and pass the resulting path into `generateWhatToSay`.",
      "confidence": "HIGH"
    },
    {
      "id": "UX-GAP-05",
      "severity": "P1",
      "title": "Vision-Incapable Providers Silently Drop Attached Screenshots",
      "evidence": "docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md:79",
      "impact": "Users attach screenshots while using text-only models (e.g. Ollama text models) unaware that image data is silently stripped, leading to unexpected incorrect answers.",
      "recommendation": "Disable or dim the screenshot attach button and display a warning toast when a vision-incapable provider is active.",
      "confidence": "HIGH"
    },
    {
      "id": "UX-GAP-06",
      "severity": "P1",
      "title": "Screen-Permission Denied Banner Wired to Audio Warning State",
      "evidence": "docs/engineering/SCREENSHOT_ANALYSIS_UX_AUDIT.md:65",
      "impact": "Screen recording permission errors can trigger mismatched warning banners or fail to surface dedicated remediation UI.",
      "recommendation": "Wire `assertScreenRecordingPermission` errors to a dedicated `screen-permission-denied` IPC event with its own dedicated banner.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    {
      "control": "Screen Recording Permission Deep-Link",
      "description": "NativelyInterface includes warning banners with direct 'Open Settings' buttons linking to macOS ScreenCapture privacy preferences."
    },
    {
      "control": "Structured Tooltip Explanations",
      "description": "Screen status chips provide informative tooltips explaining that attached screenshots are OCR processed and sent as untrusted screen context."
    }
  ],
  "unresolved_questions": [
    "Are there plans to implement background staleness checks for attached screenshots automatically across all chat modes?"
  ],
  "validation_not_run": [
    "Live execution against macOS ScreenCapture APIs or actual LLM provider endpoints was not performed."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-157",
      "model_ranges": [
        [
          1,
          157
        ]
      ]
    }
  ],
  "limitations": [
    "Review is limited to static analysis of the audit document text and provided source code snippets."
  ]
}
