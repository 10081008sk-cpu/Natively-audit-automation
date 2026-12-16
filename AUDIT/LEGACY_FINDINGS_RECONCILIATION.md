# Legacy findings register reconciliation — 2026-12-16

## Source artifact preserved

- Original: [`AUDIT/SECURITY_AND_BUG_FINDINGS.md`](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md)
- Git blob SHA: `67913d94f2b28e9ab5d6e671133c423121eea2c3`
- Original file size: 48,431 characters; 343 lines.
- The source report was read only. It was not edited, renamed, copied over, or deleted.
- It contains 32 finding/observation/update headings. This is not 32 unique defects: several IDs have multiple updates or clarifications.

## Source-commit compatibility checks

The historical finding entries cite several source baselines. Each was compared to the approved source baseline `e28476ffbeb21698f44a8eaa726e90ba803cc84d`:

| Historical baseline | Commits to approved baseline | Changed paths reported by GitHub compare | Result |
|---|---:|---|---|
| `7411883da6c8ae05ae56a07af6549dd632292969` | 63 | Five `AUDIT/*` documents only | No application source changes |
| `d0d77a731fccea099deb88ac973c01ac2cfa437b` | 68 | Five `AUDIT/*` documents only | No application source changes |
| `92fe937a1f8c0f4bba4b52467f5674cc5c3cff09` | 53 | Five `AUDIT/*` documents only | No application source changes |
| `411840ec163449fd8d59952aec57a67a7d9cd927` | 48 | Five `AUDIT/*` documents only | No application source changes |

This means the application source snapshot is unchanged between each listed historical baseline and the approved baseline. It supports carrying forward exact historical source line references for entries with a recorded baseline. It does **not** convert an open review, a hypothesis, or a finding with no recorded baseline into a verified defect.

## Disposition summary

- **7** entries: `HISTORICAL_REVIEW_VERIFIED` — the old entry had a VERIFIED* status and an exact historical source baseline; GitHub comparison confirms no application source changes from that baseline to the approved baseline.
- **3** entries: `OPEN_REVIEW` — preserve as open; do not count as verified or closed.
- **22** entries: `NEEDS_REVALIDATION` — either the historical entry had no source baseline, had no explicit status, or was an update/observation whose verification state was not explicit.
- Explicit VERIFIED* statuses in the original report: 12; of those, 5 lack a source baseline and are therefore not promoted here.
- Unclassified historical entries: 17.

## Entry-by-entry register

| ID | Original entry and line anchor | Original status | Original source baseline | Original lines | New disposition |
|---|---|---|---|---|---|
| SEC-001 | [SEC-001 — Renderer-exposed arbitrary local file read through image preview](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L32-L43) | VERIFIED_CAPABILITY; severity: Medium; confidence: High for the unbounded read capability, conditional exploitability if untrusted renderer code executes. | `7411883da6c8ae05ae56a07af6549dd632292969` | L32–L43 | `HISTORICAL_REVIEW_VERIFIED` |
| STT-001 | [STT-001 — Sherpa model package is missing a required decoder file](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L44-L56) | VERIFIED; severity: High for the imported source package's Sherpa feature; confidence: High. | `7411883da6c8ae05ae56a07af6549dd632292969` | L44–L56 | `HISTORICAL_REVIEW_VERIFIED` |
| STT-002 | [STT-002 — Sherpa failure automatically switches to Web Speech without visible notice and reports stale provider identity](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L57-L69) | VERIFIED; severity: High (privacy/consent and provider correctness); confidence: High for code path. | `7411883da6c8ae05ae56a07af6549dd632292969` | L57–L69 | `HISTORICAL_REVIEW_VERIFIED` |
| REQ-001 | [REQ-001 — Local Whisper remains a selectable runtime provider despite the recorded removal requirement](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L70-L77) | VERIFIED_REQUIREMENT_MISMATCH; severity: Medium; confidence: High. | `7411883da6c8ae05ae56a07af6549dd632292969` | L70–L77 | `HISTORICAL_REVIEW_VERIFIED` |
| REQ-002 | [REQ-002 — Sherpa adapter ignores configured recognition-language override](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L78-L84) | VERIFIED_REQUIREMENT_MISMATCH; severity: Medium; confidence: High. | `7411883da6c8ae05ae56a07af6549dd632292969` | L78–L84 | `HISTORICAL_REVIEW_VERIFIED` |
| OBS-001 | [OBS-001 — License IPC is hardcoded to an unlocked build](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L85-L89) | VERIFIED_BEHAVIOR_POLICY_UNRESOLVED; severity: Informational pending product decision; confidence: High. | `UNSPECIFIED` | L85–L89 | `NEEDS_REVALIDATION` |
| STT-003 | [STT-003 — Custom STT provider path is internally inconsistent and fails at construction](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L97-L109) | VERIFIED_SOURCE_DEFECT; severity: Medium; confidence: High. | `d0d77a731fccea099deb88ac973c01ac2cfa437b` | L97–L109 | `HISTORICAL_REVIEW_VERIFIED` |
| SEC-002 | [SEC-002 — analyze-image-file lexical containment check does not resolve symlinks](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L110-L119) | VERIFIED_PATH_VALIDATION_GAP; severity: Medium; confidence: High for the missing canonicalization. | `UNSPECIFIED` | L110–L119 | `NEEDS_REVALIDATION` |
| STT-004 | [STT-004 — Provider fallback policy is implicit and effective-provider status is stale](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L120-L131) | VERIFIED_REQUIREMENT_MISMATCH; severity: High for privacy/consent expectations; confidence: High. | `UNSPECIFIED` | L120–L131 | `NEEDS_REVALIDATION` |
| NET-001 | [NET-001 — User-defined provider endpoints have no inspected host/scheme allowlist](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L132-L137) | OPEN_THREAT_MODEL_REVIEW; severity: TBD; confidence: High that validation is absent in inspected call path, not that it is exploitable by an external attacker. | `UNSPECIFIED` | L132–L137 | `OPEN_REVIEW` |
| IPC-001 | [IPC-001 — Broad IPC handler surface lacks a common sender/frame authorization wrapper](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L138-L143) | OPEN_CHANNEL_BY_CHANNEL_REVIEW; severity: TBD. | `UNSPECIFIED` | L138–L143 | `OPEN_REVIEW` |
| WIN-001 | [WIN-001 — Navigation/window-open policy not located in reviewed window helpers](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L144-L150) | OPEN_REVIEW. | `UNSPECIFIED` | L144–L150 | `OPEN_REVIEW` |
| SEC-002 clarification | [SEC-002 clarification — the realpath helper is bypassed and has a symlink fallback flaw](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L153-L166) | VERIFIED_PATH_VALIDATION_GAP; severity: Medium; confidence: High for source behavior. | `92fe937a1f8c0f4bba4b52467f5674cc5c3cff09` | L153–L166 | `HISTORICAL_REVIEW_VERIFIED` |
| STT-005 | [STT-005 — Custom STT settings/test UI is not wired through the preload bridge](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L167-L178) | VERIFIED_INTEGRATION_DEFECT; severity: High for custom STT feature; confidence: High. | `UNSPECIFIED` | L167–L178 | `NEEDS_REVALIDATION` |
| NET-001 update | [NET-001 update — SSRF helper exists but is not wired to custom provider fetch](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L179-L184) | UNSPECIFIED | `UNSPECIFIED` | L179–L184 | `NEEDS_REVALIDATION` |
| TEST-001 | [TEST-001 — tests inspected; no execution evidence](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L185-L189) | UNSPECIFIED | `UNSPECIFIED` | L185–L189 | `NEEDS_REVALIDATION` |
| IPC-001 update | [IPC-001 update — preliminary handler authorization inventory](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L190-L200) | UNSPECIFIED | `411840ec163449fd8d59952aec57a67a7d9cd927` | L190–L200 | `NEEDS_REVALIDATION` |
| IPC-001 | [IPC-001 — Revalidation of handler inventory](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L201-L206) | UNSPECIFIED | `UNSPECIFIED` | L201–L206 | `NEEDS_REVALIDATION` |
| IPC-002 | [IPC-002 — Cropper selection events are not bound to the cropper sender](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L207-L216) | UNSPECIFIED | `UNSPECIFIED` | L207–L216 | `NEEDS_REVALIDATION` |
| INT-001 | [INT-001 — Premium KnowledgeOrchestrator modules are absent from the tracked checkout](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L217-L228) | UNSPECIFIED | `UNSPECIFIED` | L217–L228 | `NEEDS_REVALIDATION` |
| RAG cross-window cancellation | [RAG cross-window cancellation — open IPC-001 design review](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L229-L233) | UNSPECIFIED | `UNSPECIFIED` | L229–L233 | `NEEDS_REVALIDATION` |
| AUD-001 | [AUD-001 — Native audio ring-buffer overflow is not surfaced (open reliability review)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L234-L244) | UNSPECIFIED | `UNSPECIFIED` | L234–L244 | `NEEDS_REVALIDATION` |
| AUD-002 | [AUD-002 — Microphone recovery reattaches an incomplete audio-processing path](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L245-L255) | UNSPECIFIED | `UNSPECIFIED` | L245–L255 | `NEEDS_REVALIDATION` |
| REQ-003 | [REQ-003 — Sherpa initialization failure unconditionally switches to Web Speech](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L256-L262) | UNSPECIFIED | `UNSPECIFIED` | L256–L262 | `NEEDS_REVALIDATION` |
| REST-001 | [REST-001 — REST STT flush discards a final buffer below the minimum upload size](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L263-L270) | UNSPECIFIED | `UNSPECIFIED` | L263–L270 | `NEEDS_REVALIDATION` |
| STT-006 | [STT-006 — Speechmatics is offered as a provider but is not wired into the runtime provider factory](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L271-L282) | UNSPECIFIED | `UNSPECIFIED` | L271–L282 | `NEEDS_REVALIDATION` |
| STT-007 | [STT-007 — ElevenLabs streaming STT can discard buffered audio on stop during disconnect (static finding)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L283-L292) | UNSPECIFIED | `UNSPECIFIED` | L283–L292 | `NEEDS_REVALIDATION` |
| REST-002 | [REST-002 — Persisted Groq model override is lost when recognition language is applied](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L293-L304) | VERIFIED_SOURCE_DEFECT; severity: Low/Medium (configured model choice is silently ignored); confidence: High for the inspected construction path. | `UNSPECIFIED` | L293–L304 | `NEEDS_REVALIDATION` |
| NET-002 | [NET-002 — Custom OpenAI-compatible STT REST endpoint (refined)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L323-L328) | UNSPECIFIED | `UNSPECIFIED` | L323–L328 | `NEEDS_REVALIDATION` |
| NET-003 | [NET-003 — Custom LLM provider URL validation gap (refined)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L329-L334) | UNSPECIFIED | `UNSPECIFIED` | L329–L334 | `NEEDS_REVALIDATION` |
| STT-005 / STT-003 | [STT-005 / STT-003 — Custom STT UI and persistence bridge (refined)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L335-L339) | UNSPECIFIED | `UNSPECIFIED` | L335–L339 | `NEEDS_REVALIDATION` |
| IPC-001 | [IPC-001 — Shared sender authorization wrapper (additional evidence)](https://github.com/10081008sk-cpu/Natively-source-code-/blob/source-audit-NativelyTrial-1/AUDIT/SECURITY_AND_BUG_FINDINGS.md#L340-L343) | UNSPECIFIED | `UNSPECIFIED` | L340–L343 | `NEEDS_REVALIDATION` |

## Critical unresolved dependency

The historical register's `INT-001` says the premium KnowledgeOrchestrator modules are absent from the tracked checkout. The approved source tree still contains a `.gitmodules` declaration for a `premium` submodule, but no matching root gitlink/tree entry is present at the approved commit. The declared repository `Natively-AI-assistant/natively-premium` is not accessible through the connected GitHub account (API returned 404). The premium ingestion, profile, and knowledge modules therefore remain outside the auditable source snapshot. Do not mark the related feature complete until the submodule pointer and source commit are available.

## Preservation rules

1. Keep the original findings register and all original line references unchanged.
2. Use the line anchors in the table to open the exact original evidence.
3. Carry forward only the 7 baseline-backed verified entries as historical evidence; retain their original severity and confidence wording.
4. Keep the 3 open reviews open.
5. Revalidate the remaining 22 entries before treating them as current verified findings.
6. Do not change the Natively source repository as part of this audit.
