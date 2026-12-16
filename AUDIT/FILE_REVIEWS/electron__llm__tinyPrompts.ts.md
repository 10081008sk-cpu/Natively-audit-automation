# AI semantic review: electron/llm/tinyPrompts.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:33:29.896814+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 1ed6e0acb182371cd3071043d85e9e485ed18e111b391b825d26bb416fe013e1
- Bytes: 20059
- Lines: 235

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed electron/llm/tinyPrompts.ts containing compact system prompts for small or local LLMs (4B-8B parameters, <=8K context). The file exports core rules, candidate voice directives, and multiple specialized prompt templates (such as answer, recap, brainstorming, interview, sales, and technical modes) along with a synchronization set (TINY_PROMPTS_SET).",
  "responsibilities": [
    "Define compact, token-efficient system prompts tailored for smaller local language models.",
    "Enforce persona consistency, identity guards, anti-AI tells, and strict constraints regarding fact fabrication and numbers.",
    "Maintain specialized mode templates for interviews, sales, recruiting, team meetings, lectures, and technical challenges."
  ],
  "execution_flows": [
    {
      "flow_name": "Prompt Selection and Retrieval",
      "description": "External modules import specific TINY_* export constants or inspect TINY_PROMPTS_SET to bypass mode injection during LLM interactions."
    }
  ],
  "dependencies_and_callers": {
    "inferred_edges": [
      {
        "caller": "electron/llm stream or chat dispatch layers (inferred)",
        "callee": "electron/llm/tinyPrompts.ts",
        "nature": "Consumes TINY_PROMPTS_SET and prompt constants for LLM invocation."
      }
    ],
    "verified_edges": []
  },
  "findings": [],
  "positive_controls": [
    {
      "control": "Strict structural and linguistic constraints",
      "details": "Prompts explicitly ban common AI tells, enforce concise structures, and prohibit hallucination of numbers or metrics."
    },
    {
      "control": "Export set synchronization",
      "details": "Maintains an explicit ReadonlySet (TINY_PROMPTS_SET) containing the defined prompts to support deterministic runtime behavior checks."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime token-count verification or model integration tests were executed."
  ],
  "reviewed_line_ranges": [
    [
      1,
      237
    ]
  ],
  "limitations": [
    "Static review limited to code structure, formatting, and prompt safety design within the target file."
  ]
}
