# AI semantic review: electron/llm/ProviderRouter.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:33:38.416399+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: f52e9a3d89b72d9faf75e6dc614cf7199812f846be459ba3995e68fd3cdb5c9b
- Bytes: 15189
- Lines: 418

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Reviewed electron/llm/ProviderRouter.ts at commit e28476ffbeb21698f44a8eaa726e90ba803cc84d. The file defines TypeScript interfaces, classes, and helper functions for LLM provider capability routing, data scope permission policies, and state-managed circuit breaking.",
  "responsibilities": [
    "Define types for LLM provider identifiers, capabilities, statuses, and data scopes.",
    "Implement data scope policy validation helpers (getDeniedDataScopes, assertProviderDataScopes).",
    "Provide provider capability and availability evaluation via routeLLMProviders.",
    "Implement a standalone CircuitBreaker class tracking consecutive failures, half-open states, and reset timeouts.",
    "Implement the ProviderRouter class orchestrating preference-based routing, health checks, and circuit-breaker integration."
  ],
  "execution_flows": [
    {
      "flow_name": "routeLLMProviders",
      "entry_point": "routeLLMProviders(options: ProviderRouteOptions)",
      "steps": [
        "Clone availability and model state from options.",
        "Construct provider specifications for natively, groq, codex, gemini_flash, gemini_pro, openai, and claude.",
        "Order provider specs based on whether multimodal support is requested.",
        "Evaluate active data scopes against scopePolicy using getDeniedDataScopes.",
        "Map each spec through statusFor to determine availability and unavailability reasons, returning an array of ProviderAttempt objects."
      ]
    },
    {
      "flow_name": "selectProvider",
      "entry_point": "ProviderRouter.selectProvider(policy: RoutingPolicy)",
      "steps": [
        "Check if policy.privacySetting is 'local-only'; if so, return local provider 'ollama'.",
        "Filter available providers using filterHealthyProviders against health records and circuit breaker canExecute checks.",
        "Evaluate preference rules sequentially: needsVision, preferLowLatency, actionType (summary/recap), and mode.",
        "Return the selected provider choice or a default fallback provider if no specific rule matches or healthy providers are exhausted."
      ]
    }
  ],
  "dependencies_and_callers": {
    "dependencies": [],
    "callers": [
      "electron/LLMHelper.ts",
      "electron/rag/EmbeddingProviderResolver.ts",
      "electron/services/__tests__/ProviderGatewayPolicy.test.mjs",
      "electron/services/__tests__/ProviderRouting.test.mjs",
      "electron/llm/__tests__/ProviderRouter.test.mjs"
    ]
  },
  "findings": [],
  "positive_controls": [
    "Strict type definitions for provider scopes and capabilities, mitigating invalid state transitions.",
    "Explicit scope policy validation via assertProviderDataScopes before outbound handling.",
    "Encapsulated circuit breaker state machine with closed, open, and half-open thresholds preventing cascading downstream failures."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime tests or dynamic executions were performed; findings are derived solely from static code inspection of the target text and direct dependencies."
  ],
  "reviewed_line_ranges": [
    [
      1,
      453
    ]
  ],
  "limitations": [
    "Review is limited to the provided source file text and declared callers/dependencies without active runtime instrumentation or test execution."
  ]
}
