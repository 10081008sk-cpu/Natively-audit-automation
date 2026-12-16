# Call-path review: Custom Provider outbound requests

## Review identity

- Source repository: `10081008sk-cpu/Natively-source-code-`
- Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`
- Review date: 2026-12-16
- Scope: the custom-provider save/select/execute/stream path and the adjacent Curl-provider SSRF validator.
- This is a targeted cross-file call-path review, **not** a full semantic review of all 4,588 lines of `electron/LLMHelper.ts`.

## Active custom-provider path

1. Renderer bridge exposes:
   - `electron/preload.ts:1069` — `setModel()` invokes `set-model`.
   - `electron/preload.ts:1090` — `saveCustomProvider()` invokes `save-custom-provider`.
2. Main-process registration:
   - `electron/ipcHandlers.ts:1459-1484` — validates that the provider is an object with required fields and that the curl template contains `{{TEXT}}`; it does not perform URL/host/IP validation.
   - `electron/ipcHandlers.ts:2540-2552` — `set-model` passes the selected model ID and provider list into `LLMHelper.setModel()`.
3. Provider selection:
   - `electron/LLMHelper.ts:431-459` — `setModel()` selects a matching custom provider and stores it as the active custom provider.
4. Non-streaming request:
   - `electron/LLMHelper.ts:2076-2151` — `executeCustomProvider()` parses the configured curl template, substitutes prompt/context/image variables, and issues a `fetch(url, ...)` request.
   - No call to `validateUrlForSsrf()` or equivalent destination allowlist appears in this path.
5. Streaming request:
   - `electron/LLMHelper.ts:3863-3917` — `streamWithCustom()` performs the analogous request path and likewise does not apply the SSRF validator.
6. Renderer-side validation:
   - `src/lib/curl-validator.ts` checks curl-command structure and the required placeholder. It is not a main-process network destination policy and does not reject private/loopback destinations.
   - `CredentialsManager` persists the custom provider configuration; it does not provide a substitute for per-request URL authorization.

## NET-004 — P1 — Active custom-provider requests bypass SSRF destination validation

**Evidence**

- The `save-custom-provider` and `set-model` channels are exposed by the active preload.
- The save handler validates basic object shape and the `{{TEXT}}` placeholder, not the parsed destination.
- The active non-streaming and streaming custom-provider paths issue requests to the parsed URL without calling the existing SSRF validator.
- The request can carry prompt text, conversation context, configured headers, and image data after variable substitution.
- Standard `fetch` redirect handling is not constrained or revalidated in these paths.

**Impact**

A malicious or compromised renderer/configuration can direct the main process to request internal or loopback services and potentially send prompt/context/image data or configured headers to an unintended destination. This is a static trust-boundary gap; no exploit was executed.

**Recommended repair after the read-only audit**

- Enforce destination policy in the main process when saving and immediately before every request.
- Validate the final URL after variable substitution.
- Resolve and reject private, loopback, link-local, multicast, and reserved IPv4/IPv6 destinations unless a specific local endpoint has been explicitly approved by the user.
- Pin/revalidate DNS results to reduce rebinding risk.
- Disable redirects or validate every redirect destination before following it.
- Apply the same policy to streaming and non-streaming paths.
- Keep custom-provider support, but make local/private endpoint use an explicit, visible trust decision.

## Adjacent Curl-provider validator

### NET-005 — P2 — Conditional SSRF bypasses in `validateUrlForSsrf()`

**Evidence**

- `electron/utils/curlUtils.ts:194-235` performs string-based host checks and a parsed-URL protocol check.
- It rejects exact `127.0.0.1`, but later permits HTTP whenever `hostname.startsWith('127.')`; therefore `http://127.0.0.2` is accepted.
- It checks the hostname string only; it does not resolve A/AAAA records and reject private addresses returned by DNS.
- The active Curl-provider request uses Axios without an explicit redirect restriction or redirect-target revalidation.
- This validator is used by the Curl-provider path, while the inspected `switch-to-curl-provider` handler is not exposed by the active preload. Current reachability of that path is therefore conditional.

**Disposition**

The CodeQL scheme warning itself is not the core issue: the later protocol check rejects non-HTTPS schemes except the broad 127.* exception. The manual review identified the separate loopback/DNS/redirect weaknesses above. Keep NET-005 conditional until the Curl-provider activation path is fully traced.

## Related network findings retained

- `NET-001`, `NET-002`, and `NET-003` in the legacy findings register remain separate endpoint/provider review items.
- This report does not claim that a normal user configuring a custom endpoint is malicious; it records that the main process does not enforce a safe destination boundary when renderer-controlled provider configuration is used.

## Review limits

- Only the cited call path was traced; the entire `LLMHelper.ts` file is not marked AI_REVIEWED.
- No network requests were executed and no source code was changed.
