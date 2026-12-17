# AI semantic review: electron/utils/emailUtils.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-17T08:53:28.045163+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 28af9ec9750db616fe77346b54db0d329ca2fa9aab27fef8e9f002d3e0f9131e
- Bytes: 4235
- Lines: 137

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed electron/utils/emailUtils.ts containing utility functions for extracting email addresses, constructing mailto links and Gmail compose URLs, generating subjects, formatting LLM email prompts, parsing names, and interacting with the clipboard.",
  "responsibilities": [
    "Extract valid email addresses from conversation transcripts via regular expressions",
    "Construct mailto: and Gmail compose URLs with properly encoded query parameters",
    "Generate consistent meeting follow-up email subjects and prompt inputs",
    "Parse and normalize recipient names from attendee information strings",
    "Provide a renderer-process helper for writing text to the system clipboard"
  ],
  "execution_flows": [
    {
      "flow_name": "extractEmailsFromTranscript",
      "trigger": "Post-call processing or UI component requesting attendee emails from a transcript",
      "steps": [
        "Iterates over transcript entries",
        "Applies regex to search for email patterns in entry text",
        "Normalizes found emails to lowercase and adds them to a Set to ensure uniqueness",
        "Returns unique email addresses as an array"
      ]
    },
    {
      "flow_name": "buildMailtoLink / buildGmailComposeUrl",
      "trigger": "User clicking an action to open an email draft or web mail composer",
      "steps": [
        "Encodes parameters such as recipient, subject, and body using URLSearchParams",
        "Applies custom replacements if needed (e.g., handling spaces for mailto links)",
        "Returns the final formatted URI string"
      ]
    }
  ],
  "dependencies_and_callers": [
    "dependencies",
    "callers"
  ],
  "findings": [],
  "positive_controls": [
    "Input text cleaning strips out potentially problematic characters (such as double quotes and asterisks) during subject line generation.",
    "Email addresses are converted to lowercase and deduplicated using a Set during extraction.",
    "Proper use of URLSearchParams and encodeURIComponent ensures parameters are safely formatted for web URIs."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime environment available to test regular expression match precision against adversarial or edge-case input strings.",
    "Clipboard utility depends on browser/renderer APIs (navigator.clipboard) which are assumed to be available in the target Electron renderer context."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-137",
      "model_ranges": [
        [
          1,
          137
        ]
      ]
    }
  ],
  "limitations": [
    "Static review completed without dynamic execution or verification of the surrounding Electron renderer/main process integration."
  ]
}
