# CodeQL triage — 2026-12-16

## Scan identity

- Workflow: [Natively Source Validation run #1](https://github.com/10081008sk-cpu/Natively-audit-automation/actions/runs/49804694546)
- Source repository: `10081008sk-cpu/Natively-source-code-`
- Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`
- Language configuration: JavaScript/TypeScript; build mode `none`.
- Scan coverage reported by CodeQL: 288 TypeScript, 86 JavaScript, 10 HTML files.
- SARIF result count: **14**.
- SARIF was retained as a workflow artifact; the run did not publish code-scanning alerts to the automation repository.

## Finding-by-finding triage

| # | Source location | CodeQL rule | Assessment | Disposition |
|---:|---|---|---|---|
| 1 | `electron/ipcHandlers.ts:4099` | `js/insecure-randomness` | `Math.random()` is used to create a meeting/session identifier for dynamic-action context, not an authentication token or secret. | Likely false positive |
| 2 | `electron/main/AnalyticsService.ts:121` | `js/insecure-randomness` | Generates an analytics session identifier. No security-token use found in the surrounding code. | Likely false positive |
| 3 | `electron/main/AnalyticsService.ts:591` | `js/insecure-randomness` | Starts a new analytics session identifier. | Likely false positive |
| 4 | `electron/main.ts:2761` | `js/insecure-randomness` | Generates a meeting session ID alongside `Date.now()`; not used as an authorization secret. | Likely false positive |
| 5 | `electron/main.ts:2854` | `js/insecure-randomness` | Generates a per-meeting telemetry/action-context ID, not an authentication token. | Likely false positive |
| 6 | `electron/audio/RestSTT.ts:376` | `js/incomplete-url-substring-sanitization` | The substring test selects a Speechmatics-specific request field; it is not the endpoint authorization check. A custom endpoint remains a separate network trust-boundary review item. | Likely false positive for this rule; network review remains open |
| 7 | `src/components/AboutSection.tsx:44` | `js/incomplete-url-substring-sanitization` | The substring check is used for donation-link UI tracking, not as the main-process external-URL security allowlist. | Likely false positive |
| 8 | `electron/utils/curlUtils.ts:183` | `js/incomplete-url-scheme-check` | The later protocol check mitigates the specific non-HTTPS scheme warning, but manual review found separate SSRF gaps: HTTP to any `127.*` host (including `127.0.0.2`), no DNS/private-IP resolution check, and no redirect-target revalidation. The active custom-provider path bypasses this validator entirely. | Specific CodeQL scheme alert likely false positive; manual NET-004 (P1) and NET-005 (P2 conditional) recorded separately |
| 9 | `electron/llm/__tests__/ConversationSummarizer.test.mjs:30` | `js/bad-tag-filter` | The finding is in a test file, not production code. | Test-only |
| 10 | `electron/ScreenshotHelper.ts:594` | `js/incomplete-multi-character-sanitization` | The quoted path is constructed internally from `screenshotDir` and `uuidv4()`; the reviewed call path does not supply a renderer-controlled filename. | Likely false positive |
| 11 | `electron/live-interview/CodeExecutor.ts:217` | `js/incomplete-multi-character-sanitization` | The local Python fallback embeds source code in an `execSync` shell command after escaping quotes/newlines only. Shell metacharacters such as command substitution are not neutralized. The registered IPC handlers are not exposed by the active `preload.ts` bridge, which exposes only `stopLiveInterview` for this feature; all inspected windows load `preload.js` from `electron/preload.ts`. | **Conditional P1** — not proven reachable through the current renderer bridge |
| 12 | `src/components/NativelyInterface.tsx:184` | `js/incomplete-sanitization` | The inspected sanitizer is used on text before prompt processing; no HTML sink was found in this component at the flagged call path. | Likely false positive; renderer-sink review remains separate |
| 13 | `src/components/NativelyInterface.tsx:186` | `js/incomplete-sanitization` | Same sanitizer/call-path context as item 12. | Likely false positive |
| 14 | `electron/main.ts:3958` | `js/identity-replacement` | The expression `.replace(/\\+/g, '+')` replaces plus signs with plus signs; no security-sensitive transformation is performed. | Likely false positive |

## Conditional CodeExecutor risk

The code-execution path deserves explicit retention even though current reachability was not established:

- `electron/live-interview/CodeExecutor.ts:69-90,190-225` implements remote-engine attempts and a local fallback. The local JavaScript path uses Node's `vm` module, which is not a security boundary for hostile code. The Python path interpolates source into an `execSync` shell command and does not escape shell command substitution/metacharacters.
- `electron/ipcHandlers.ts:4537-4567` registers `live-interview:analyze-code` and `live-interview:execute-code`.
- The active `electron/preload.ts` does not expose either channel; the alternative `electron/preload/index.ts` is not used by the inspected active BrowserWindow helpers.
- Therefore this is recorded as `CONDITIONAL_STATIC`, not as a confirmed remotely reachable RCE. If either channel is exposed later, treat it as a P0/P1 security blocker and replace local execution with a hardened OS/container sandbox with no ambient filesystem, network, or process privileges.

## Overall disposition

- 14 CodeQL results manually triaged.
- 13 are likely false positives, test-only, or low-risk findings based on the inspected source context.
- 1 is a conditional high-risk code-execution path whose current renderer reachability was not established.
- No CodeQL result was silently discarded. The CodeQL scheme alert is distinct from the manual SSRF gaps now recorded as NET-004 and NET-005. The active custom-provider path has a confirmed static destination-validation gap; the Curl-provider validator issue remains conditional.
- No Natively source code was modified.
