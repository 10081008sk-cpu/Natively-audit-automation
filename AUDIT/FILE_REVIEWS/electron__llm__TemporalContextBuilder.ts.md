# AI semantic review: electron/llm/TemporalContextBuilder.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:32:31.082223+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 8aa4d06f604f9b97ea6cea642a44ecf465cb513ef49e4b4a0c6edb2b40170a3f
- Bytes: 7331
- Lines: 211

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "The target file 'electron/llm/TemporalContextBuilder.ts' implements a temporal Retrieval-Augmented Generation (RAG) context builder for the application's 'What should I say?' feature. It processes recent transcripts, filters out expired items based on a time window, analyzes tone indicators, identifies role contexts, formats recent assistant answers to prevent repetition, and provides formatted prompt sections for LLM injection.",
  "responsibilities": [
    "Extract tone signals (technical, formal, casual, conversational) from assistant response histories using regex pattern matching and confidence score normalization.",
    "Determine role context ('responding_to_interviewer', 'responding_to_user', or 'general') by inspecting recent context item turns.",
    "Format and truncate previous assistant responses to supply anti-repetition guidance to the prompt assembler.",
    "Format raw context items into a weighted transcript string where interviewer turns are explicitly flagged.",
    "Build a cohesive TemporalContext object incorporating time-filtered transcript elements, assistant histories, role constraints, and tone signals.",
    "Serialize TemporalContext into XML-like structured blocks for downstream LLM prompt insertion."
  ],
  "execution_flows": [
    {
      "flow_name": "buildTemporalContext",
      "description": "Calculates a time cutoff from windowSeconds, filters recent transcript context items and assistant history, extracts tone signals and role context, formats items into a string transcript and previous response strings, and returns a unified TemporalContext object."
    },
    {
      "flow_name": "formatTemporalContextForPrompt",
      "description": "Takes a TemporalContext structure and compiles it into an array of string components (previous response blocks, tone guidance instructions, and role context definitions) joined by newlines for direct inclusion in LLM prompts."
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [],
    "callers": [
      {
        "caller_file": "docs/engineering/SCREENSHOT_ANALYSIS_CALL_GRAPH.md",
        "description": "References buildTemporalContext as part of the IntelligenceEngine orchestration flow for 'What should I say?' generation."
      }
    ]
  },
  "findings": [
    {
      "id": "TCB-01",
      "severity": "LOW",
      "title": "Potential Regular Expression Denial of Service (ReDoS) via Complex Alternation / Patterns on Large Unbounded Text",
      "evidence": "electron/llm/TemporalContextBuilder.ts:51",
      "impact": "If an attacker or long-running session populates combinedText with maliciously crafted strings containing deeply nested or repeated tokens matching the dynamic regex arrays, regex evaluation could consume excessive CPU cycles on the main thread.",
      "recommendation": "Limit maximum text lengths analyzed in extractToneSignals, or pre-sanitize inputs and avoid complex backtracking patterns in regex arrays.",
      "confidence": "MEDIUM"
    },
    {
      "id": "TCB-02",
      "severity": "INFO",
      "title": "Unsanitized Transcript Text Injection into LLM Context Prompts",
      "evidence": "electron/llm/TemporalContextBuilder.ts:161",
      "impact": "Transcript turns and previous assistant responses are directly interpolated into string templates and prompt structures without neutralization of XML/HTML-like metacharacters. While typically passed to LLMs where prompt instruction separation handles boundaries, malformed or prompt-injected transcript inputs could alter model behavior.",
      "recommendation": "Ensure transcript inputs or dynamic strings originating from user or audio streams are properly escaped or bounded inside clear tags (e.g., standard XML escaping) if strict prompt compartmentalization is required.",
      "confidence": "LOW"
    }
  ],
  "positive_controls": [
    "Clean TypeScript interfaces explicitly defining types for AssistantResponse, ContextItem, TemporalContext, and ToneSignal.",
    "Robust time-window filtering ensures stale history items older than windowSeconds are efficiently excluded.",
    "Confidence scores are strictly bounded between 0 and 1 using Math.min(..., 1), preventing out-of-range weight values.",
    "Defensive checks handle empty history and transcript arrays gracefully across all helper functions."
  ],
  "unresolved_questions": [
    "Are transcript items sanitized before being stored in contextItems to prevent malicious prompt injection from external audio streams or transcript sources?"
  ],
  "validation_not_run": [
    "Dynamic execution or unit testing of tone extraction regex matches under high-load conditions.",
    "Integration testing with live LLM prompt dispatch."
  ],
  "reviewed_line_ranges": [
    [
      1,
      230
    ]
  ],
  "limitations": [
    "Static review limited to the provided file contents and documentation references without live runtime tracing or execution logs."
  ]
}
