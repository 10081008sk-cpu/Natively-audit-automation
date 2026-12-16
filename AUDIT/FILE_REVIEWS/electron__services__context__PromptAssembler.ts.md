# AI semantic review: electron/services/context/PromptAssembler.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T21:43:06.638523+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 403dc2e7ddc15f4a5f8187f0102ee7400246d9e52f1e5347b95ee0e0aa11c44a
- Bytes: 19149
- Lines: 465

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: PromptAssembler.ts implements centralized, structured context assembly with typed blocks and explicit trust levels for Electron AI workflows. It replaces raw string concatenation, ensuring proper prioritization, escaping of user content, regex-based prompt injection neutralization, and token budget enforcement across diverse data sources (transcripts, screens, assistant history, mode policies, and reference files).",
  "responsibilities": [
    "Assemble a structured ContextPacket from multiple typed inputs",
    "Maintain strict trust-level ordering among context blocks",
    "Enforce model token budgets via prioritized block truncation/dropping",
    "Escape user-controlled content to prevent XML/markup boundary breakout",
    "Neutralize known prompt-injection patterns in mode references and files"
  ],
  "execution_flows": [
    {
      "flow_name": "assemble",
      "description": "Takes parameters (transcript, screen context, mode context, meeting history, prior responses, token budget, system prompt), builds typed context blocks based on available inputs, enforces token budgets, sorts by trust priority, and flattens into a structured user message string returned inside a ContextPacket."
    }
  ],
  "dependencies_and_callers": [
    "direct_dependencies",
    "verified_callers"
  ],
  "findings": [
    {
      "id": "PA-01",
      "severity": "LOW",
      "title": "Primitive Token Estimation Heuristic",
      "evidence": "electron/services/context/PromptAssembler.ts:51",
      "impact": "Using `text.length / 4` as a token estimation proxy can lead to inaccurate budget calculations, particularly with non-ASCII characters, code blocks, or heavily escaped XML entities, potentially causing unexpected context truncation or token limit overflows on downstream LLM providers.",
      "recommendation": "Use a robust tokenizer library (such as tiktoken or model-specific token counters) if precise budget alignment is required, or maintain a conservative safety buffer (which the implementation partially attempts via 85% safety factors).",
      "confidence": "HIGH"
    },
    {
      "id": "PA-02",
      "severity": "LOW",
      "title": "Hardcoded Truncation Limit Constants",
      "evidence": "electron/services/context/PromptAssembler.ts:251",
      "impact": "Fixed maximum character limits (e.g., `maxLength = 2000` for screen context, `MAX_FILE_CHARS = 12_000`) are applied independently of the overall token budget, which may discard useful content when ample budget remains or include too much text when budgets are tight.",
      "recommendation": "Dynamically scale per-block character limits relative to the remaining overall token budget rather than relying solely on static cutoffs.",
      "confidence": "MEDIUM"
    }
  ],
  "positive_controls": [
    "Explicit trust-level separation prevents untrusted screen OCR, user transcripts, and reference files from overriding developer/system/mode policies.",
    "Centralized XML-escaping (`escapeUserContent`) safeguards against markup tag injection and prompt boundary confusion.",
    "Pattern-based detection and redaction (`escapePromptInjection`) intercepts common direct injection attempts like 'ignore previous instructions'.",
    "Deterministic token budget enforcement drops or truncates lowest-trust blocks first before affecting critical system or mode instructions."
  ],
  "unresolved_questions": [
    "Are there edge cases where complex multi-byte unicode sequences or heavily nested JSON payloads skew the token budget calculation beyond the conservative safety margin?"
  ],
  "validation_not_run": [
    "Live execution of PromptAssembler within the electron application runtime.",
    "Dynamic fuzz testing against novel prompt injection vectors."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-465",
      "model_ranges": [
        [
          1,
          465
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review restricted to the provided file and immediate dependency context. Does not assess runtime behavior of downstream LLM APIs."
  ]
}
