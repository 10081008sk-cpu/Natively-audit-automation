# AI semantic review: electron/IntelligenceManager.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T18:41:41.215824+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: 930a68f05f759d774cca2e080e34c11306a0f3620286a6682d3d83c63813f7dd
- Bytes: 11852
- Lines: 320

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "IntelligenceManager is a well-structured, thin facade class in the Electron main process layer that delegates core intelligence functions to specialized sub-modules: SessionTracker, IntelligenceEngine, and MeetingPersistence. It maintains full backward compatibility for legacy callers while promoting clean separation of concerns, robust error handling, and privacy/retention controls.",
  "responsibilities": [
    "Extend Node.js EventEmitter to pass through real-time intelligence and coaching events.",
    "Delegate context, meeting metadata, and transcript operations to SessionTracker.",
    "Delegate LLM mode routing, suggestions, and prompt executions to IntelligenceEngine.",
    "Delegate meeting stop/save/recovery lifecycles to MeetingPersistence.",
    "Enforce meeting retention policies (e.g., 7-day or 30-day cleanups).",
    "Persist prompt outputs using LastPromptOutputWriter utility via usage callbacks."
  ],
  "execution_flows": [
    "Constructor initializes SessionTracker, registers a usage logging callback with saveLastPromptOutput, initializes IntelligenceEngine and MeetingPersistence, and hooks up forwardEngineEvents().",
    "Transcript and suggestion handlers route incoming segments directly to underlying sub-modules (session or engine).",
    "Meeting life-cycle actions (stopMeeting, recoverUnprocessedMeetings) delegate to MeetingPersistence.",
    "Retention cleanup evaluates settings via SettingsManager, calculates cutoff timestamps, and prunes old meetings through DatabaseManager."
  ],
  "dependencies_and_callers": [
    {
      "type": "dependency",
      "path": "electron/SessionTracker.ts",
      "verified": true,
      "relationship": "Manages transcript segments, session state, epoch compaction, and assistant response history."
    },
    {
      "type": "dependency",
      "path": "electron/IntelligenceEngine.ts",
      "verified": true,
      "relationship": "Handles LLM mode execution, streaming tokens, intent classification, and action emissions."
    },
    {
      "type": "dependency",
      "path": "electron/MeetingPersistence.ts",
      "verified": true,
      "relationship": "Manages meeting termination, background processing, summaries, and persistence."
    },
    {
      "type": "dependency",
      "path": "electron/LLMHelper.ts",
      "verified": true,
      "relationship": "Provides core LLM API client connectivity across multiple providers."
    },
    {
      "type": "dependency",
      "path": "electron/db/DatabaseManager.ts",
      "verified": true,
      "relationship": "Handles database persistence operations and meeting retrieval/deletion."
    },
    {
      "type": "caller",
      "path": "electron/ipcHandlers.ts",
      "verified": true,
      "relationship": "Instantiates and interacts with IntelligenceManager to execute IPC-driven intelligence requests."
    }
  ],
  "findings": [],
  "positive_controls": [
    "Clean Separation of Concerns: The facade delegates state, execution, and persistence cleanly into isolated modules.",
    "Defensive Error Handling: Try/catch blocks protect operations like retention cleanup from crashing the main process.",
    "Backward Compatibility: Re-exports relevant TypeScript types and mirrors existing event listeners."
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "Full integration test suite execution with live LLM endpoints was not run as this is a static code review."
  ],
  "reviewed_line_ranges": [
    [
      1,
      350
    ]
  ],
  "limitations": [
    "Review is restricted to the provided IntelligenceManager.ts source file and direct dependency context, verifying syntax, structure, and architectural boundaries without dynamic runtime analysis."
  ]
}
