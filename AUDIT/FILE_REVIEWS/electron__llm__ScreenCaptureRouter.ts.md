# AI semantic review: electron/llm/ScreenCaptureRouter.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T19:32:29.615159+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 8b522caaeab1563594d38ad60fc554e6b7ce7ca63620d29a288807bdcaaf5629
- Bytes: 17692
- Lines: 457

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "The target file 'electron/llm/ScreenCaptureRouter.ts' implements a routing mechanism for screen captures based on semantic contexts classified by VisionPipeline. It processes images and extracted text using LLM helper tools (Gemini chats), extracts structured code blocks, bullets, approaches, and edge cases, and provides fallback code generators across multiple languages.",
  "responsibilities": [
    "Route screen capture analysis to appropriate prompt builders based on semantic context types.",
    "Interact with LLMHelper to obtain AI-driven analysis of images and text.",
    "Extract code blocks, bullet points, technical approaches, and edge cases from unstructured LLM text responses.",
    "Generate fallback multi-language stub/solution code based on heuristic pattern matching against detected text and languages."
  ],
  "execution_flows": [
    {
      "flow_name": "routeScreenCapture",
      "entry_point": "routeScreenCapture(llmHelper, pipelineResult, imagePaths, activeProvider)",
      "steps": [
        "Extract semantic context and build contextual summary labels.",
        "Switch on semanticContext.contextType to select corresponding prompt builders ('natural_random_image', 'code_editor_ide', 'technical_question_problem', 'error_trace_console', 'app_web_ui', 'chart_graph_table', 'complex_text_document', or default).",
        "Invoke llmHelper.chatWithGemini(prompt, imagePaths) with generated prompts.",
        "Optionally extract code blocks, bullet points, approach steps, edge cases, or causal steps from the LLM response.",
        "Return a structured RouterResult containing the type, summary, explanation, approach, edgeCases, and generated/extracted code."
      ]
    }
  ],
  "dependencies_and_callers": {
    "dependencies": [
      {
        "path": "electron/llm/VisionPipeline.ts",
        "imported_symbols": [
          "VisionPipelineResult",
          "ImageContext"
        ]
      },
      {
        "path": "electron/LLMHelper.ts",
        "imported_symbols": [
          "LLMHelper"
        ]
      }
    ],
    "callers": [
      {
        "path": "electron/services/screen/ScreenUnderstandingService.ts",
        "verified": false,
        "notes": "Inferred from heuristic architecture edge candidate indicating usage of extraction/routing."
      }
    ]
  },
  "findings": [],
  "positive_controls": [
    "Graceful fallback generation: Implements generateMultiLanguageCode to supply structured template code when LLM responses do not return explicit code blocks or fail to parse.",
    "Strict type definitions: Interfaces CodeGenerationOutput and RouterResult establish robust contracts for downstream consumption.",
    "Modularized prompt engineering: Prompts are separated into clear semantic functions (e.g., buildCodeAnalysisPrompt, buildTerminalLogPrompt, buildUIAnalysisPrompt) allowing provider-specific tailoring."
  ],
  "unresolved_questions": [
    "Are there size limits or safety checks enforced on image paths before they are passed into chatWithGemini?",
    "Does LLMHelper.chatWithGemini handle rate-limiting and timeouts internally, or should calling code implement guardrails?"
  ],
  "validation_not_run": [
    "Dynamic runtime unit testing or integration testing against live Gemini API endpoints."
  ],
  "reviewed_line_ranges": [
    [
      1,
      513
    ]
  ],
  "limitations": [
    "Static code review covering only the provided file text and immediate dependencies. Runtime verification and complete app-wide sign-off were not performed."
  ]
}
