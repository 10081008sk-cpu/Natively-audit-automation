# AI semantic review: electron/llm/FollowUpLLM.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:21:30.950456+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: f291a355df3dfb135259f7585b37bafe427646d746d10396f4ccb16f302e2019
- Bytes: 1663
- Lines: 39

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "FollowUpLLM.ts provides a specialized wrapper around LLMHelper to handle refinement and follow-up generation tasks based on a previous answer and user request. It dynamically selects between 'tiny' and 'universal' prompts depending on model configuration tiers and supports both standard async generation and asynchronous generators for streaming outputs.",
  "responsibilities": [
    "Manage prompt resolution based on LLMHelper tier settings ('tiny' vs universal).",
    "Construct structured refinement messages combining previous answers and user requests.",
    "Handle context fitting via LLMHelper.",
    "Provide non-streaming complete generation via async/await loops over streams.",
    "Provide streaming capabilities via AsyncGenerator yielding chunks."
  ],
  "execution_flows": [
    {
      "flow_name": "generate",
      "trigger": "External caller invokes generate(previousAnswer, refinementRequest, context)",
      "steps": [
        "Construct prompt message combining previous answer and refinement request.",
        "Fit optional context for the current model using llmHelper.fitContextForCurrentModel.",
        "Resolve the appropriate prompt using resolvePrompt().",
        "Stream chunks from llmHelper.streamChat and aggregate them into a full string response.",
        "Catch and log exceptions, returning an empty string on failure."
      ]
    },
    {
      "flow_name": "generateStream",
      "trigger": "External caller invokes generateStream(previousAnswer, refinementRequest, context)",
      "steps": [
        "Construct prompt message combining previous answer and refinement request.",
        "Fit optional context for the current model using llmHelper.fitContextForCurrentModel.",
        "Resolve the appropriate prompt using resolvePrompt().",
        "Delegate generator via yield* llmHelper.streamChat(...).",
        "Catch and log exceptions within generator bounds."
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      "electron/LLMHelper.ts",
      "electron/llm/prompts.ts",
      "electron/llm/tinyPrompts.ts"
    ],
    "verified_callers": [
      "electron/IntelligenceEngine.ts"
    ]
  },
  "findings": [],
  "positive_controls": [
    {
      "id": "CTRL-01",
      "category": "Error Resilience",
      "description": "Comprehensive try/catch error handling in both asynchronous generation and streaming generators, preventing unhandled promise rejections or stream crashes from bubbling up ungracefully."
    },
    {
      "id": "CTRL-02",
      "category": "Resource Management",
      "description": "Context constraints are properly respected via explicit calls to fitContextForCurrentModel."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No dynamic execution, unit testing, or integration tests were executed against this target file."
  ],
  "reviewed_line_ranges": [
    [
      1,
      38
    ]
  ],
  "limitations": [
    "Static code review performed solely on the provided target file content and explicit direct dependency snippets."
  ]
}
