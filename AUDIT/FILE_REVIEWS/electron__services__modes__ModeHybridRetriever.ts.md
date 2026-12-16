# AI semantic review: electron/services/modes/ModeHybridRetriever.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T21:51:34.264147+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 3c013bf6389b2972810348cb2051861073d8422dedc8ee42637824245103e3a8
- Bytes: 29045
- Lines: 754

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the complete ModeHybridRetriever.ts file (commit e28476ffbeb21698f44a8eaa726e90ba803cc84d), which implements hybrid FTS/BM25 and vector semantic search over mode reference files with graceful lexical fallback, token budgeting, XML formatting with zero-trust safety guards, and telemetry tracking.",
  "responsibilities": [
    "Manage SQLite index state for file-hash tracking and incremental re-indexing of mode reference files.",
    "Perform hybrid retrieval combining BM25/FTS text matching with vector semantic cosine similarity.",
    "Implement robust error recovery and graceful degradation to lexical search if the embedding pipeline fails or is unavailable.",
    "Enforce strict token budgeting and chunk deduplication per file.",
    "Format retrieved chunks into safe XML structures containing citation payloads and trust-level guard tags.",
    "Emit throttled telemetry for fallback events via the centralized TelemetryService."
  ],
  "execution_flows": [
    {
      "flow_name": "retrieve",
      "trigger": "External caller invokes retrieve() with query, modeId, and reference files.",
      "steps": [
        "Check if files list is empty; return empty context if so.",
        "Tokenize and filter query text via wordsOf(); short-circuit with fallback shape if no valid query words remain.",
        "Extract/chunk reference files via getModeFileChunks().",
        "Compute adaptive score threshold based on hasTranscript and query token size.",
        "Check embedding availability via isEmbeddingAvailable(); perform hybrid retrieval if ready, otherwise fallback to lexical retrieval and emit telemetry.",
        "Sort candidates by combined score descending, deduplicate per file, enforce token budget, and format context into XML output with citations."
      ]
    },
    {
      "flow_name": "performHybridRetrieval",
      "trigger": "Invoked by retrieve() when embedding pipeline is ready.",
      "steps": [
        "Embed query text asynchronously using embeddingPipeline.getEmbeddingForQuery().",
        "Batch-embed all chunk texts via getEmbeddings() (with fallback to parallel getEmbedding calls if batch method is missing).",
        "Handle batch embedding errors by catching exceptions, logging warnings, and gracefully degrading to sparse/empty embeddings so FTS relevance carries through.",
        "Compute FTS and vector cosine similarity scores for each candidate, combine them using alpha weighting, and filter by adaptive minimum score."
      ]
    }
  ],
  "dependencies_and_callers": [
    "dependencies",
    "callers"
  ],
  "findings": [
    {
      "id": "FINDING-MODE-01",
      "severity": "LOW",
      "title": "Use of `any` type assertions in database row processing",
      "evidence": "electron/services/modes/ModeHybridRetriever.ts:133",
      "impact": "Reduces TypeScript type safety when extracting rows from SQLite query results.",
      "recommendation": "Define explicit TypeScript interfaces for database row shapes instead of casting to `any`.",
      "confidence": "HIGH"
    }
  ],
  "positive_controls": [
    "Graceful degradation pattern: Automatically falls back to lexical-only FTS retrieval if the embedding provider throws or is unready.",
    "Defensive batch embedding error handling: Catches exceptions during batch chunk embedding and degrades gracefully rather than failing the entire request.",
    "Prompt injection and grounding security: Escapes XML characters in text content and enforces untrusted reference trust-levels in formatted output XML blocks.",
    "Throttled telemetry emission: Debounces fallback telemetry events (60-second window per modeId and reason) to prevent log flooding during prolonged outages."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No dynamic runtime execution or unit tests were run against this code segment."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-754",
      "model_ranges": [
        [
          1,
          754
        ]
      ]
    }
  ],
  "limitations": [
    "Static code analysis review only; runtime behavior, database schema correctness, and embedding provider integration depend on execution environment constraints."
  ]
}
