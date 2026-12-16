# AI semantic review: electron/rag/prompts.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T20:24:30.295176+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: a9fa3a49ec422022ea32653e469570ca7b11ca4386c87d8cc90c4b614bc16cff
- Bytes: 3606
- Lines: 96

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed electron/rag/prompts.ts which defines RAG-specific system prompts, intent-specific hints, fallback messages, and prompt assembly helper functions for meeting Q&A. The file provides clean separation of prompt templates and formatting logic used by RAGManager.",
  "responsibilities": [
    "Define system prompt templates for meeting-scoped and global RAG queries",
    "Define intent-specific prompt hints (decision recall, speaker lookup, action items, summary, open question)",
    "Define fallback strings for missing or partial contexts",
    "Provide prompt construction and variable substitution function (buildRAGPrompt)"
  ],
  "execution_flows": [
    {
      "flow_name": "buildRAGPrompt",
      "steps": [
        "Selects MEETING_RAG_SYSTEM_PROMPT or GLOBAL_RAG_SYSTEM_PROMPT based on scope ('meeting' or 'global')",
        "Retrieves corresponding intent hint from INTENT_HINTS",
        "Performs string replacement for {intentHint}, {context}, and {query}"
      ]
    }
  ],
  "dependencies_and_callers": [
    "dependencies",
    "callers"
  ],
  "findings": [],
  "positive_controls": [
    {
      "title": "Clear Prompt Guardrails",
      "evidence": "electron/rag/prompts.ts:25-37",
      "description": "System prompts explicitly instruct the LLM to avoid mentioning internal retrieval terms (like chunks, database, retrieval, context) and enforce strict factual constraints (NEVER guess or infer)."
    },
    {
      "title": "Type-Safe Intent Mapping",
      "evidence": "electron/rag/prompts.ts:13-20",
      "description": "INTENT_HINTS is explicitly typed against QueryIntent, ensuring all detected intent types have corresponding prompt adjustments or fallbacks."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime tests or model response evaluations were performed."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-96",
      "model_ranges": [
        [
          1,
          96
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review of template definitions and string substitution utility only; did not evaluate resulting token usage or LLM alignment behavior at runtime."
  ]
}
