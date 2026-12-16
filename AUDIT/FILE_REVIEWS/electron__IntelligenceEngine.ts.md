# AI semantic review: electron/IntelligenceEngine.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:51:38.059935+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 76260ea4d03a34fc7eb87c1d5df2fcc2ef1fea26d7d3ebcc0805f4bb1e94b431
- Bytes: 50470
- Lines: 1209

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed electron/IntelligenceEngine.ts (SHA-256: 76260ea4d03a34fc7eb87c1d5df2fcc2ef1fea26d7d3ebcc0805f4bb1e94b431) against secure-code and architecture standards. The class implements LLM mode routing, orchestration, speculative inference, concurrency tracking via generation IDs and AbortControllers, and dynamic action detection. The code structure is generally robust, clean, and properly encapsulates state management away from UI layers.",
  "responsibilities": [
    "Manage active intelligence modes (assist, what_to_say, follow_up, recap, clarify, manual, follow_up_questions, code_hint, brainstorm).",
    "Orchestrate calls to mode-specific LLM wrappers and handle asynchronous response streaming.",
    "Manage conversation context and coordinate with SessionTracker for session state and history.",
    "Implement speculative inference logic for high-confidence interim transcript segments with Jaccard similarity thresholding.",
    "Handle concurrency control, generation tracking, and abort signal propagation to cancel stale streaming tokens.",
    "Emit domain events (e.g., assist_update, suggested_answer, negotiation_coaching, dynamic_action_emitted) to listeners."
  ],
  "execution_flows": [
    "handleTranscript -> SessionTracker.handleTranscript -> maybeSpeculate -> runWhatShouldISay (speculative pre-fetch) OR detectAndEmitDynamicActions.",
    "handleSuggestionTrigger -> planSuggestionTrigger (intent/planner classification) -> runPlannerDecision (clarify, recap, follow_up_questions, brainstorm, silent) OR runWhatShouldISay (answer path with speculative cache reuse).",
    "Mode runner methods (runAssistMode, runWhatShouldISay, runFollowUp, runRecap, runClarify, runFollowUpQuestions, runManualAnswer, runCodeHint, runBrainstorm) -> initialize mode state -> validate LLM presence -> run streaming/generation loops with generationId/abort checks -> emit results and usage statistics -> reset activeMode to 'idle'."
  ],
  "dependencies_and_callers": [
    {
      "dependency": "LLMHelper",
      "nature": "direct",
      "verified": true
    },
    {
      "dependency": "SessionTracker",
      "nature": "direct",
      "verified": true
    },
    {
      "dependency": "llm modules (AnswerLLM, AssistLLM, BrainstormLLM, ClarifyLLM, CodeHintLLM, FollowUpLLM, FollowUpQuestionsLLM, RecapLLM, WhatToAnswerLLM)",
      "nature": "direct",
      "verified": true
    },
    {
      "dependency": "DynamicActionEngine",
      "nature": "direct",
      "verified": true
    },
    {
      "dependency": "IntelligenceManager",
      "nature": "caller (inferred from analysis docs and architecture edges)",
      "verified": false
    }
  ],
  "findings": [],
  "positive_controls": [
    "Robust concurrency control via incrementing `currentGenerationId` and asynchronous generator termination (`stream.return(undefined)`) to cancel stale network requests.",
    "Defensive validation of inputs and robust error handling across all asynchronous mode execution paths (wrapping in try/catch and cleanly resetting to 'idle').",
    "Proper throttling and cooldown management (`triggerCooldown`, duplicate final trigger suppression, speculative confidence checks).",
    "Safe isolation of auxiliary subsystems (dynamic action detection errors are caught and swallowed so they never disrupt primary answer pipelines)."
  ],
  "unresolved_questions": [
    "Are there additional upper-layer concurrency constraints in IntelligenceManager ensuring multiple sessions cannot concurrently instantiate overlapping engine loops on the same shared store?"
  ],
  "validation_not_run": [
    "Dynamic runtime test execution or integration testing against live LLM endpoints."
  ],
  "reviewed_line_ranges": [
    [
      1,
      1031
    ]
  ],
  "limitations": [
    "Static code review performed solely on the provided target file and available direct dependency context; runtime state verification was not performed."
  ]
}
