# AI semantic review: electron/services/ModeContextRetriever.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T21:51:34.090468+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: ffe3e341e2b529e4b90a1e6f03bebdebe2e253c69bc686b196f15cd8caf0a322
- Bytes: 10206
- Lines: 251

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the ModeContextRetriever.ts module (commit e28476ffbeb21698f44a8eaa726e90ba803cc84d), which implements lexical chunk retrieval, token budgeting, XML framing with grounding guards, and hybrid retrieval orchestration (FTS/BM25 + vector search) via ModeHybridRetriever. The code is well-structured, implements adaptive thresholds for short queries lacking transcripts, securely escapes XML special characters, and handles database unavailability with throttled telemetry logging.",
  "responsibilities": [
    "Extract and tokenize query text and reference files/custom contexts using robust normalization (handling English possessives and contractions).",
    "Calculate relevance scores per chunk using an adaptive similarity threshold (scaling down for short queries when no transcript is present).",
    "Enforce token budgets and top-K limits when selecting retrieved text snippets.",
    "Format retrieved snippets into XML blocks wrapped with untrusted-evidence grounding guard instructions.",
    "Orchestrate hybrid semantic and lexical retrieval via ModeHybridRetriever with graceful degradation and telemetry fallback tracking."
  ],
  "execution_flows": [
    {
      "flow_name": "Lexical Retrieval (retrieve)",
      "trigger": "Caller invokes retrieve(mode, files, options)",
      "steps": [
        "Combine options.query and options.transcript into queryText and tokenize via wordsOf().",
        "Short-circuit with fallback if queryWords size is 0.",
        "Collect text sources from mode.customContext and valid reference files.",
        "Calculate adaptiveThreshold based on transcript presence and query size.",
        "Chunk each source text, score each chunk using scoreChunk(), and filter against adaptiveThreshold.",
        "Sort candidates by score descending, then accumulate snippets within tokenBudget and topK constraints.",
        "If no snippets match, return usedFallback: true; otherwise, format snippets into XML with grounding guards and return."
      ]
    },
    {
      "flow_name": "Hybrid Retrieval (retrieveHybrid)",
      "trigger": "Caller invokes retrieveHybrid(mode, files, options)",
      "steps": [
        "Lazy-initialize _hybridRetriever on first use, checking DatabaseManager for an active SQLite database.",
        "If database is unavailable, emit throttled fallback telemetry via ModeHybridRetriever.emitFallbackTelemetryStatic and return fallback result.",
        "Delegate retrieval to ModeHybridRetriever.retrieve with combined query text, modeId, files, and transcript availability flag."
      ]
    }
  ],
  "dependencies_and_callers": [
    {
      "dependency": "electron/services/ModesManager.ts",
      "nature": "Caller / Container",
      "verified": true
    },
    {
      "dependency": "electron/services/modes/ModeHybridRetriever.ts",
      "nature": "Direct Dependency",
      "verified": true
    },
    {
      "dependency": "electron/rag/VectorStore.ts",
      "nature": "Direct Dependency",
      "verified": true
    },
    {
      "dependency": "electron/rag/EmbeddingPipeline.ts",
      "nature": "Direct Dependency",
      "verified": true
    },
    {
      "dependency": "electron/db/DatabaseManager.ts",
      "nature": "Direct Dependency",
      "verified": true
    }
  ],
  "findings": [],
  "positive_controls": [
    {
      "control": "XML Injection Prevention",
      "evidence": "electron/services/ModeContextRetriever.ts:168",
      "description": "All dynamic content inserted into the XML structure (mode names, snippet texts, and payload JSON attributes) is rigorously escaped using escapeXmlText and encodePayload."
    },
    {
      "control": "Adaptive Relevance Threshold",
      "evidence": "electron/services/ModeContextRetriever.ts:117",
      "description": "Scales the relevance threshold down for short queries when no transcript is present, preventing over-rejection of relevant chunks while avoiding noise flooding."
    },
    {
      "control": "Graceful Degradation and Throttled Telemetry",
      "evidence": "electron/services/ModeContextRetriever.ts:223",
      "description": "Handles database unavailability gracefully by emitting throttled fallback telemetry and returning fallback structures rather than throwing unhandled exceptions."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "Dynamic runtime unit tests for ModeContextRetriever and ModeHybridRetriever interaction.",
    "Performance benchmarking of chunk scoring under large reference file inputs."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-251",
      "model_ranges": [
        [
          1,
          251
        ]
      ]
    }
  ],
  "limitations": [
    "Static code review performed without executing application runtime tests or interacting with live SQLite/vector extension drivers."
  ]
}
