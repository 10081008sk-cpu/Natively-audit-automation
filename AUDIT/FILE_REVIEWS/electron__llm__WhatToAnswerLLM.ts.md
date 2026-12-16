# AI semantic review: electron/llm/WhatToAnswerLLM.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:41:37.653661+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: e7f49d7036397c4e8ff75002db5c543e6e7600264678a21fbf7aecd6be80d99b
- Bytes: 13392
- Lines: 252

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed target file electron/llm/WhatToAnswerLLM.ts at commit e28476ffbeb21698f44a8eaa726e90ba803cc84d along with direct dependency and caller contexts. WhatToAnswerLLM coordinates multi-stage prompt generation, mode context retrieval (hybrid/lexical), latency telemetry measurement, prompt assembly via PromptAssembler, and post-generation code bug sanity checking.",
  "responsibilities": [
    "Manage streaming and non-streaming LLM response generation for active conversations and screen context tasks.",
    "Perform capability checks for image/vision support and yield privacy/capability warning messages if unsupported.",
    "Dynamically retrieve and incorporate mode context blocks using either hybrid retrieval or lexical fallbacks.",
    "Fit transcripts to model context windows using token budgeting.",
    "Resolve active mode prompt suffixes and assemble final payloads using PromptAssembler.",
    "Execute post-stream sanity checks for code bugs using CodeSanityCheck without interrupting the user streaming contract.",
    "Measure and log pipeline stage latencies when MEASURE_LATENCY is enabled."
  ],
  "execution_flows": [
    {
      "flow_name": "generateStream",
      "trigger": "Called by IntelligenceEngine or test runners to produce streaming suggestions.",
      "steps": [
        "Check latency measurement flag (MEASURE).",
        "Verify image attachment capabilities against LLMHelper; yield fallback warning if vision unsupported.",
        "Construct dynamic action and intent context parts including screen vision instructions if images are attached.",
        "Dynamically load ModesManager if not set, and fetch active mode context via buildRetrievedActiveModeContextBlockHybrid or buildRetrievedActiveModeContextBlock fallback.",
        "Calculate token budget and fit transcript via llmHelper.fitContextForCurrentModel.",
        "Resolve base system prompt (tiny vs universal) and layer active mode prompt suffix.",
        "Assemble prompt packet using PromptAssembler.",
        "Iterate over llmHelper.streamChat, yielding tokens and measuring per-token latency.",
        "Buffer streamed output and pass to checkAnswerForCodeBugs for asynchronous/post-stream code sanity checking (logging warnings on failure).",
        "Log stage-by-stage latency metrics if MEASURE is true.",
        "Catch errors and yield a fallback retry prompt."
      ]
    },
    {
      "flow_name": "generate",
      "trigger": "Deprecated non-streaming wrapper.",
      "steps": [
        "Iterate over generateStream chunks, concatenate them, and return the full string."
      ]
    }
  ],
  "dependencies_and_callers": {
    "direct_dependencies": [
      "electron/LLMHelper.ts",
      "electron/llm/prompts.ts",
      "electron/llm/tinyPrompts.ts",
      "electron/llm/modelCapabilities.ts",
      "electron/llm/TemporalContextBuilder.ts",
      "electron/llm/IntentClassifier.ts",
      "electron/services/screen/ScreenContextService.ts",
      "electron/services/context/PromptAssembler.ts",
      "electron/llm/CodeSanityCheck.ts",
      "electron/services/ModesManager (dynamically required)"
    ],
    "callers": [
      "electron/IntelligenceEngine.ts",
      "electron/llm/__tests__/suggestionPromptAssembly.test.mjs",
      "electron/test/erp-1hour-real.test.ts",
      "electron/test/what-to-answer-latency.test.ts"
    ]
  },
  "findings": [
    {
      "id": "WTA-01",
      "severity": "LOW",
      "title": "Dynamic CommonJS require inside async generator function",
      "evidence": "electron/llm/WhatToAnswerLLM.ts:90",
      "impact": "Dynamic `require('../services/ModesManager')` performed inside the stream generator loop causes synchronous module loading overhead on execution paths where `this.modesManager` is not pre-injected.",
      "recommendation": "Initialize or import ModesManager statically or at module scope if circular dependency constraints permit, or cache the required module reference.",
      "confidence": "HIGH"
    },
    {
      "id": "WTA-02",
      "severity": "LOW",
      "title": "Generic catch block type assertion suppression",
      "evidence": "electron/llm/WhatToAnswerLLM.ts:114",
      "impact": "Catch blocks use `_err: any` and access `_err?.message` which lacks strict type checking.",
      "recommendation": "Type catch clause variables as `unknown` and perform explicit type narrowing or checking.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    "Clean separation of concerns with PromptAssembler for typed context packet assembly.",
    "Defensive checks against model image capabilities before transmitting multimodal payloads.",
    "Non-blocking post-stream code sanity checking ensuring bug detection telemetry does not disrupt the live user streaming experience.",
    "Robust latency telemetry breakdown when MEASURE_LATENCY is enabled."
  ],
  "unresolved_questions": [
    "Are there scenarios where ModesManager instance resolution fails permanently, and should fallback handling be more explicitly surfaced to telemetry?"
  ],
  "validation_not_run": [
    "Dynamic runtime execution of generateStream with live LLM API keys.",
    "Integration tests involving real Ollama or cloud provider streaming responses."
  ],
  "reviewed_line_ranges": [
    [
      1,
      230
    ]
  ],
  "limitations": [
    "Static code review performed without live environment execution or runtime instrumentation."
  ]
}
