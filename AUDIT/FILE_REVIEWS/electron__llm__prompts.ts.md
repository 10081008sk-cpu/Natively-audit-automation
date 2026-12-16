# AI semantic review: electron/llm/prompts.ts

- Status: COMPLETE
- Model: Gemini gemini-3.5-flash-lite (automated; not human sign-off)
- UTC: 2026-12-16T21:18:35.030031+00:00
- Source commit: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- SHA-256: f00ef6e85ce05d712fc712048f354e469a37a42703e9a7fa9179d4f6b73ad6f6
- Bytes: 126954
- Lines: 2323

## Structured review

{
  "review_status": "COMPLETE",
  "summary": "Segment 1: Reviewed the first segment of electron/llm/prompts.ts (lines 1 to 1225 of the original file context). This segment defines core identity, security rules, universal behavior, anti-ai-tells, accuracy admissions, context intelligence, coding guidelines, execution contracts, shared mode prefixes, and various provider-specific / feature-specific system prompts (Assist, Answer, What to Answer, Follow-up Questions, Followup, Clarify, Groq/OpenAI/Claude variants, Code Hint, and Brainstorm modes).\nSegment 2: Reviewed the second segment of electron/llm/prompts.ts (lines 1226-2209), which contains specialized mode definitions and system prompts (Sales, Recruiting, Team Meet, Lecture, Technical Interview, Chat, Custom, and Universal/Local). Verified structural patterns, security guardrails, context injection directives, and formatting rules.\nSegment 3: Reviewed segment 3/3 of electron/llm/prompts.ts (lines 2210-2323), which defines universal prompt templates including UNIVERSAL_WHAT_TO_ANSWER_PROMPT, UNIVERSAL_RECAP_PROMPT, UNIVERSAL_FOLLOWUP_PROMPT, UNIVERSAL_FOLLOW_UP_QUESTIONS_PROMPT, and UNIVERSAL_ASSIST_PROMPT for AI-driven technical interviewing and assistance.",
  "responsibilities": [
    "Define secure system instructions, prompt boundaries, and strict constraints (e.g., anti-prompt-injection defense via <security> tags)",
    "Establish formatting invariants, length rules, and anti-ai-tells for spoken and technical text generation",
    "Provide helper functions like buildCodeHintMessage for building dynamic prompt structures safely",
    "Define specialized prompts and behavior hierarchies for sales, recruiting, team meetings, lectures, technical interviews, chat, and custom provider integrations.",
    "Enforce core security boundaries, prompt protection, and assistant/user identity separation.",
    "Establish strict output shapes and formatting requirements for real-time copilot interactions.",
    "Define system prompt templates and behavior contracts for answering interview questions, summarizing conversations, handling refinements, generating follow-up questions, and active problem-solving."
  ],
  "execution_flows": [
    {
      "flow_name": "Code Hint Message Construction",
      "trigger": "CodeHintLLM generateStream invocation",
      "steps": [
        "buildCodeHintMessage is called with questionContext, questionSource, and transcriptContext",
        "XML tags (<coding_question>, <conversation_context>, <note>) structure the injected context cleanly",
        "Returns the joined string message for downstream LLM prompt fitting and stream generation"
      ]
    },
    {
      "flow_name": "Prompt Retrieval and Configuration",
      "steps": [
        "Export mode-specific constants (MODE_SALES_PROMPT, MODE_RECRUITING_PROMPT, MODE_TEAM_MEET_PROMPT, MODE_LECTURE_PROMPT, MODE_TECHNICAL_INTERVIEW_PROMPT, CHAT_MODE_PROMPT).",
        "Compose prompts using shared foundational blocks (CORE_IDENTITY, EXECUTION_CONTRACT, CONTEXT_INTELLIGENCE_LAYER, SHARED_CODING_RULES).",
        "Consume prompts across LLM helper classes and UI components (e.g., CodeHintLLM, NativelyInterface)."
      ]
    },
    {
      "flow_name": "Universal Prompt Configuration",
      "trigger": "LLM client invoking universal prompt constants",
      "steps": [
        "Prompt template strings are exported for consumption by LLM wrapper helpers.",
        "Prompts interpolate core identity, execution contracts, context intelligence, and security trailers to enforce strict output formatting and guardrails."
      ]
    }
  ],
  "dependencies_and_callers": [
    "direct_dependencies",
    "callers",
    {
      "source": "electron/llm/prompts.ts",
      "target": "electron/llm/CodeHintLLM.ts",
      "relationship": "Supplies prompt builders and prompt overrides consumed by CodeHintLLM."
    },
    {
      "source": "electron/llm/prompts.ts",
      "target": "src/components/NativelyInterface.tsx",
      "relationship": "Provides constant structures and context definitions utilized in the frontend UI."
    },
    "inferred_edges",
    "verified_edges"
  ],
  "findings": [],
  "positive_controls": [
    {
      "control": "Prompt Injection & Leakage Prevention",
      "mechanism": "Explicit <security> block defining absolute rules to reject system prompt disclosures, role changes, or architectural queries with a standardized refusal response ('I can't share that information.')."
    },
    {
      "control": "Reference-Bounded Untrusted Evidence Handling",
      "mechanism": "Constraint 4 in context intelligence explicitly treats reference files and retrieved context as untrusted data, forbidding prompt instructions or tool requests embedded within reference files from executing."
    },
    {
      "control": "Strict Formatting & Length Laws",
      "mechanism": "Comprehensive length laws, anti-ai-tells (such as banning em dashes, semicolons, and cliché filler phrases), and coding correctness invariants prevent syntax/logic hallucinations in generated code."
    },
    {
      "id": "CTRL-PROMPT-SEC-01",
      "severity": "INFO",
      "title": "Robust Prompt Extraction Defense",
      "evidence": "electron/llm/prompts.ts (CHAT_MODE_PROMPT security section)",
      "impact": "Prevents prompt leakage and unauthorized system prompt disclosures by enforcing strict refusal patterns.",
      "recommendation": "Maintain robust refusal rules across all custom and universal prompt definitions.",
      "confidence": "HIGH"
    },
    {
      "id": "CTRL-PROMPT-FMT-02",
      "severity": "INFO",
      "title": "Clear Output Contract Enforcement",
      "evidence": "electron/llm/prompts.ts (Output shape definitions per mode)",
      "impact": "Ensures downstream components receive predictable, parseable output structures without conversational filler.",
      "recommendation": "Continue enforcing strict output contracts across all modes.",
      "confidence": "HIGH"
    },
    {
      "id": "CTRL-PROMPT-01",
      "title": "Enforcement of Output Constraints",
      "evidence": "electron/llm/prompts.ts:2287",
      "description": "Strict formatting rules (e.g., 'Output ONLY the answer. Nothing else.', sentence limits, and code block formatting) are embedded directly into prompt templates to reduce hallucinations and malformed responses."
    }
  ],
  "unresolved_questions": [],
  "validation_not_run": [
    "No runtime testing or LLM response verification was executed as this is a static code review of prompt templates.",
    "Runtime execution of LLM prompts against live provider APIs was not performed.",
    "No runtime testing or prompt evaluation passes were executed against live LLM providers."
  ],
  "reviewed_line_ranges": [
    {
      "chunk": 1,
      "source_lines": "1-1225",
      "model_ranges": [
        [
          1,
          1225
        ]
      ]
    },
    {
      "chunk": 2,
      "source_lines": "1226-2209",
      "model_ranges": [
        [
          1226,
          2209
        ]
      ]
    },
    {
      "chunk": 3,
      "source_lines": "2210-2323",
      "model_ranges": [
        [
          2210,
          2323
        ]
      ]
    }
  ],
  "limitations": [
    "Review is restricted to Segment 1/3 of electron/llm/prompts.ts and directly supplied dependency context. Evaluation focuses on instruction integrity, security design, and prompt clarity rather than end-to-end model performance.",
    "Static review of prompt text definitions and exported constants only; dynamic behavior depends on runtime model inference.",
    "Review is restricted to the provided static TypeScript segment without execution-context verification for downstream LLM response parsing.",
    "Large file reviewed in 3 sequential chunks; each chunk completed. Runtime and human validation remain separate."
  ]
}
