# IPC channel map — approved source commit e28476ffbeb21698f44a8eaa726e90ba803cc84d

Generated from read-only source extraction on 2026-12-16.

- Source: `10081008sk-cpu/Natively-source-code-`
- `electron/ipcHandlers.ts` Git blob SHA: `a6112bafe3bac00a7200aacd3329e104e195e076`; lines: 4702.
- `electron/preload.ts` Git blob SHA: `30fc0638e0f2bb9cc366991e8a376ef2e7dd0c30`; lines: 1538.
- `safeHandle` registrations: 269 (269 unique channels).
- Literal preload `ipcRenderer.invoke` calls: 251 (250 unique channels).
- Preload `send` calls: 7 (4 unique).
- Preload event subscriptions: 90 (89 unique).
- Direct `ipcMain.handle/on` channel literals found in the inspected main/handler files: 18.
- Keybind registrations found: 3.
- Preload channels not found in the primary handler/main/keybind registries: 5.
- Handler registrations not exposed by the active preload: 35.

## Registration inventory

| Line | Channel | Static risk markers in handler block |
|---:|---|---|
| 69 | `test-release-fetch` | window |
| 97 | `license:activate` | license-premium |
| 102 | `license:check-premium` | license-premium |
| 104 | `license:get-details` | license-premium |
| 109 | `license:check-premium-async` | license-premium |
| 110 | `license:deactivate` | license-premium |
| 114 | `license:get-hardware-id` | license-premium |
| 116 | `get-recognition-languages` | — |
| 120 | `get-ai-response-languages` | — |
| 124 | `set-ai-response-language` | credentials |
| 145 | `get-stt-language` | credentials,audio-stt |
| 150 | `get-ai-response-language` | credentials |
| 154 | `update-content-dimensions` | sender-auth,window |
| 185 | `update-content-dimensions-centered` | sender-auth,window |
| 197 | `set-window-mode` | — |
| 203 | `delete-screenshot` | filesystem,screenshot-image |
| 214 | `take-screenshot` | screenshot-image |
| 224 | `capture-and-process-screenshot` | screenshot-image |
| 234 | `vision-pipeline:trigger` | — |
| 242 | `get-image-preview` | screenshot-image |
| 250 | `take-selective-screenshot` | screenshot-image |
| 263 | `get-screenshots` | screenshot-image |
| 290 | `toggle-window` | — |
| 294 | `show-window` | — |
| 299 | `hide-window` | — |
| 303 | `show-overlay` | — |
| 307 | `hide-overlay` | — |
| 311 | `get-meeting-active` | audio-stt |
| 317 | `get-stt-pipeline-diagnostics` | audio-stt |
| 327 | `reset-queues` | screenshot-image |
| 339 | `get-donation-status` | — |
| 349 | `mark-donation-toast-shown` | — |
| 355 | `set-donation-complete` | — |
| 363 | `generate-suggestion` | — |
| 384 | `finalize-mic-stt` | audio-stt |
| 389 | `analyze-image-file` | filesystem,screenshot-image |
| 405 | `gemini-chat` | credentials |
| 468 | `gemini-chat-stream` | sender-auth,credentials |
| 588 | `quit-app` | — |
| 592 | `quit-and-install-update` | — |
| 603 | `delete-meeting` | — |
| 607 | `check-for-updates` | — |
| 618 | `download-update` | — |
| 630 | `move-window-left` | — |
| 634 | `move-window-right` | — |
| 638 | `move-window-up` | — |
| 642 | `move-window-down` | — |
| 646 | `center-and-show-window` | — |
| 651 | `window-minimize` | — |
| 655 | `window-maximize` | — |
| 659 | `window-close` | — |
| 663 | `window-is-maximized` | — |
| 668 | `toggle-settings-window` | — |
| 673 | `settings:open-tab` | window |
| 682 | `close-settings-window` | — |
| 688 | `set-undetectable` | — |
| 693 | `set-disguise` | — |
| 698 | `get-undetectable` | license-premium |
| 703 | `set-overlay-mouse-passthrough` | — |
| 708 | `toggle-overlay-mouse-passthrough` | — |
| 713 | `get-overlay-mouse-passthrough` | — |
| 717 | `get-disguise` | — |
| 721 | `set-open-at-login` | — |
| 730 | `get-open-at-login` | — |
| 735 | `get-verbose-logging` | — |
| 739 | `set-verbose-logging` | — |
| 744 | `get-meeting-retention` | — |
| 748 | `set-meeting-retention` | window |
| 761 | `get-provider-data-scopes` | — |
| 765 | `set-provider-data-scopes` | window,screenshot-image |
| 785 | `get-screen-understanding-mode` | — |
| 789 | `set-screen-understanding-mode` | window |
| 802 | `get-technical-interview-vision-first` | — |
| 806 | `set-technical-interview-vision-first` | window |
| 822 | `get-technical-interview-direct-vision` | — |
| 825 | `set-technical-interview-direct-vision` | window |
| 838 | `get-log-file-path` | — |
| 846 | `open-log-file` | filesystem,process-exec |
| 873 | `log-error-to-main` | — |
| 887 | `get-arch` | — |
| 891 | `get-os-version` | — |
| 913 | `get-current-llm-config` | — |
| 927 | `get-available-ollama-models` | — |
| 938 | `switch-to-ollama` | — |
| 949 | `force-restart-ollama` | — |
| 960 | `restart-ollama` | — |
| 975 | `ensure-ollama-running` | — |
| 985 | `switch-to-gemini` | credentials |
| 1004 | `set-gemini-api-key` | credentials |
| 1027 | `set-groq-api-key` | credentials |
| 1048 | `set-openai-api-key` | credentials |
| 1069 | `set-claude-api-key` | credentials |
| 1094 | `set-natively-api-key` | credentials,window,audio-stt,license-premium |
| 1175 | `get-natively-usage` | network,credentials |
| 1207 | `invalidate-natively-usage-cache` | credentials |
| 1215 | `trial:start` | network,credentials,audio-stt,license-premium |
| 1264 | `trial:status` | network,credentials |
| 1287 | `trial:get-local` | credentials |
| 1308 | `trial:convert` | network,credentials |
| 1328 | `trial:end-byok` | process-exec,network,credentials,window,audio-stt,license-premium |
| 1407 | `trial:wipe-profile-data` | process-exec,audio-stt,license-premium |
| 1444 | `get-custom-providers` | credentials |
| 1459 | `save-custom-provider` | credentials |
| 1491 | `delete-custom-provider` | credentials |
| 1504 | `switch-to-custom-provider` | credentials |
| 1534 | `get-curl-providers` | credentials |
| 1544 | `save-curl-provider` | credentials |
| 1555 | `delete-curl-provider` | credentials |
| 1566 | `switch-to-curl-provider` | credentials |
| 1589 | `get-stored-credentials` | credentials,audio-stt |
| 1659 | `fetch-provider-models` | credentials |
| 1686 | `set-provider-preferred-model` | credentials,audio-stt |
| 1699 | `set-stt-provider` | credentials,window,audio-stt |
| 1719 | `set-custom-stt-config` | credentials,window,audio-stt |
| 1755 | `get-stt-provider` | credentials,audio-stt |
| 1764 | `set-groq-stt-api-key` | credentials,window,audio-stt |
| 1778 | `set-openai-stt-api-key` | credentials,window,audio-stt |
| 1792 | `set-openai-stt-base-url` | credentials,window,audio-stt |
| 1809 | `set-deepgram-api-key` | credentials,window |
| 1823 | `set-groq-stt-model` | credentials,audio-stt |
| 1838 | `set-elevenlabs-api-key` | credentials,window |
| 1852 | `set-azure-api-key` | credentials |
| 1863 | `set-azure-region` | credentials,audio-stt |
| 1878 | `set-ibmwatson-api-key` | credentials |
| 1889 | `set-soniox-api-key` | credentials,window |
| 1903 | `set-ibmwatson-region` | credentials,audio-stt |
| 1924 | `test-stt-connection` | network,credentials,audio-stt |
| 2195 | `local-whisper-get-models` | audio-stt |
| 2207 | `local-whisper-set-model` | audio-stt |
| 2219 | `local-whisper-get-channel-config` | audio-stt |
| 2229 | `local-whisper-set-channel-config` | audio-stt |
| 2241 | `local-whisper-delete-model` | audio-stt |
| 2251 | `local-whisper-start-download` | sender-auth,audio-stt |
| 2293 | `local-whisper-preload` | audio-stt |
| 2316 | `local-whisper-get-hardware` | audio-stt |
| 2321 | `test-llm-connection` | network,credentials |
| 2404 | `get-groq-fast-text-mode` | audio-stt |
| 2414 | `set-groq-fast-text-mode` | window,audio-stt |
| 2433 | `get-codex-cli-config` | — |
| 2442 | `set-codex-cli-config` | — |
| 2459 | `test-codex-cli` | credentials |
| 2490 | `get-execution-engines` | — |
| 2501 | `set-execution-engines` | credentials,window |
| 2526 | `test-execution-engine` | credentials |
| 2540 | `set-model` | credentials,window |
| 2571 | `set-default-model` | credentials,window |
| 2602 | `get-default-model` | credentials |
| 2615 | `show-model-selector` | — |
| 2619 | `hide-model-selector` | — |
| 2623 | `toggle-model-selector` | — |
| 2633 | `model-selector:close-if-open` | audio-stt |
| 2644 | `native-audio-status` | audio-stt |
| 2649 | `get-input-devices` | audio-stt |
| 2653 | `get-output-devices` | audio-stt |
| 2657 | `start-audio-test` | audio-stt |
| 2662 | `stop-audio-test` | audio-stt |
| 2667 | `get-only-interviewer-mode` | — |
| 2671 | `set-only-interviewer-mode` | — |
| 2677 | `get-noise-cancellation-enabled` | — |
| 2681 | `set-noise-cancellation-enabled` | — |
| 2687 | `get-mock-interview-mode` | — |
| 2691 | `set-mock-interview-mode` | — |
| 2697 | `set-recognition-language` | — |
| 2706 | `start-meeting` | — |
| 2716 | `end-meeting` | — |
| 2726 | `force-end-meeting` | — |
| 2736 | `get-recent-meetings` | — |
| 2741 | `get-meeting-details` | — |
| 2746 | `update-meeting-title` | — |
| 2750 | `update-meeting-summary` | — |
| 2754 | `seed-demo` | — |
| 2768 | `flush-database` | — |
| 2773 | `open-external` | process-exec,network |
| 2799 | `generate-assist` | window |
| 2829 | `generate-what-to-say` | credentials,screenshot-image |
| 2985 | `generate-clarify` | window,audio-stt |
| 3030 | `generate-code-hint` | screenshot-image |
| 3072 | `generate-brainstorm` | screenshot-image |
| 3114 | `get-action-button-mode` | — |
| 3120 | `set-action-button-mode` | window |
| 3135 | `generate-follow-up` | — |
| 3146 | `generate-recap` | — |
| 3157 | `generate-follow-up-questions` | — |
| 3168 | `submit-manual-question` | — |
| 3179 | `get-intelligence-context` | — |
| 3193 | `reset-intelligence` | — |
| 3206 | `dynamic-action:accept` | — |
| 3233 | `dynamic-action:dismiss` | — |
| 3251 | `dynamic-action:list` | — |
| 3260 | `test-inject-transcript` | — |
| 3276 | `test-get-mode-context` | — |
| 3293 | `select-service-account` | filesystem,credentials |
| 3324 | `theme:get-mode` | — |
| 3332 | `theme:set-mode` | — |
| 3341 | `calendar-connect` | — |
| 3352 | `calendar-disconnect` | — |
| 3358 | `get-calendar-status` | — |
| 3363 | `get-upcoming-events` | — |
| 3368 | `calendar-refresh` | — |
| 3378 | `generate-followup-email` | — |
| 3402 | `extract-emails-from-transcript` | — |
| 3412 | `get-calendar-attendees` | — |
| 3435 | `open-mailto` | process-exec |
| 3455 | `rag:query-meeting` | sender-auth |
| 3505 | `rag:query-live` | sender-auth |
| 3554 | `rag:query-global` | sender-auth |
| 3587 | `rag:cancel-query` | — |
| 3602 | `rag:is-meeting-processed` | — |
| 3613 | `rag:reindex-incompatible-meetings` | — |
| 3626 | `rag:get-queue-status` | — |
| 3633 | `rag:retry-embeddings` | — |
| 3644 | `profile:upload-resume` | filesystem,license-premium |
| 3664 | `profile:get-status` | — |
| 3684 | `profile:set-mode` | license-premium |
| 3705 | `profile:delete` | license-premium |
| 3719 | `profile:get-profile` | — |
| 3729 | `profile:select-file` | filesystem |
| 3752 | `profile:upload-jd` | filesystem,license-premium |
| 3772 | `profile:delete-jd` | license-premium |
| 3786 | `profile:research-company` | credentials,license-premium |
| 3839 | `profile:generate-negotiation` | license-premium |
| 3869 | `profile:get-negotiation-state` | — |
| 3884 | `profile:reset-negotiation` | — |
| 3899 | `profile:get-notes` | — |
| 3908 | `profile:save-notes` | credentials,license-premium |
| 3931 | `set-tavily-api-key` | credentials |
| 3948 | `set-overlay-opacity` | window |
| 3961 | `permissions:check` | audio-stt |
| 3971 | `permissions:request-mic` | audio-stt |
| 3984 | `modes:get-all` | — |
| 4000 | `modes:get-active` | — |
| 4010 | `modes:create` | license-premium |
| 4025 | `modes:update` | license-premium |
| 4048 | `modes:delete` | license-premium |
| 4060 | `modes:set-active` | window,license-premium |
| 4123 | `modes:get-reference-files` | — |
| 4133 | `modes:upload-reference-file` | filesystem,credentials,license-premium |
| 4282 | `modes:delete-reference-file` | license-premium |
| 4296 | `modes:get-note-sections` | — |
| 4306 | `modes:add-note-section` | license-premium |
| 4318 | `modes:update-note-section` | license-premium |
| 4330 | `modes:delete-note-section` | license-premium |
| 4342 | `modes:remove-all-note-sections` | window,license-premium |
| 4369 | `phone-mirror:get-info` | — |
| 4373 | `phone-mirror:enable` | — |
| 4382 | `phone-mirror:disable` | — |
| 4387 | `phone-mirror:set-lan` | — |
| 4396 | `phone-mirror:rotate-token` | credentials,window |
| 4444 | `live-interview:start` | window |
| 4457 | `live-interview:stop` | window |
| 4469 | `live-interview:status` | — |
| 4473 | `live-interview:process-transcript` | audio-stt |
| 4484 | `live-interview:transcribe-audio` | network,credentials,audio-stt |
| 4537 | `live-interview:analyze-code` | window |
| 4557 | `live-interview:execute-code` | — |
| 4568 | `whisper-download-model` | filesystem,process-exec,audio-stt |
| 4614 | `native-pipeline:process-transcript` | — |
| 4625 | `native-pipeline:process-audio` | audio-stt |
| 4637 | `native-pipeline:initialize` | — |
| 4648 | `native-pipeline:cancel-stream` | — |
| 4653 | `native-pipeline:clear-awaiting-language` | — |
| 4658 | `native-pipeline:get-history` | — |
| 4668 | `native-pipeline:shutdown` | — |
| 4673 | `stop-live-interview` | — |
| 4680 | `knowledge-base:get-settings` | — |
| 4681 | `knowledge-base:update-settings` | — |
| 4685 | `knowledge-base:add-document` | — |
| 4693 | `knowledge-base:remove-document` | — |
| 4697 | `knowledge-base:clear` | — |

## Preload-only channel names requiring a full repository caller/handler trace

- `log-ui-event`
- `toggle-advanced-settings`
- `set-speechmatics-stt-api-key`
- `get-speechmatics-stt-api-key`
- `test-speechmatics-connection`

## Handler-only channels (not exposed by the active preload)

- `vision-pipeline:trigger`
- `reset-queues`
- `gemini-chat`
- `center-and-show-window`
- `log-error-to-main`
- `restart-ollama`
- `invalidate-natively-usage-cache`
- `switch-to-custom-provider`
- `get-curl-providers`
- `save-curl-provider`
- `delete-curl-provider`
- `switch-to-curl-provider`
- `set-custom-stt-config`
- `local-whisper-get-channel-config`
- `local-whisper-set-channel-config`
- `get-execution-engines`
- `set-execution-engines`
- `test-execution-engine`
- `show-model-selector`
- `hide-model-selector`
- `force-end-meeting`
- `live-interview:start`
- `live-interview:stop`
- `live-interview:status`
- `live-interview:process-transcript`
- `live-interview:transcribe-audio`
- `live-interview:analyze-code`
- `live-interview:execute-code`
- `native-pipeline:process-transcript`
- `native-pipeline:process-audio`
- `native-pipeline:initialize`
- `native-pipeline:cancel-stream`
- `native-pipeline:clear-awaiting-language`
- `native-pipeline:get-history`
- `native-pipeline:shutdown`

## Channel-prefix distribution

| Prefix | Handler count |
|---|---:|
| `get` | 45 |
| `set` | 44 |
| `profile` | 14 |
| `modes` | 14 |
| `generate` | 10 |
| `local` | 8 |
| `native` | 8 |
| `rag` | 8 |
| `test` | 7 |
| `live` | 7 |
| `license` | 6 |
| `trial` | 6 |
| `phone` | 5 |
| `knowledge` | 5 |
| `update` | 4 |
| `delete` | 4 |
| `toggle` | 4 |
| `move` | 4 |
| `window` | 4 |
| `switch` | 4 |
| `show` | 3 |
| `hide` | 3 |
| `open` | 3 |
| `dynamic` | 3 |
| `calendar` | 3 |
| `take` | 2 |
| `reset` | 2 |
| `gemini` | 2 |
| `quit` | 2 |
| `force` | 2 |
| `save` | 2 |
| `start` | 2 |
| `stop` | 2 |
| `theme` | 2 |
| `permissions` | 2 |
| `capture` | 1 |
| `vision` | 1 |
| `mark` | 1 |
| `finalize` | 1 |
| `analyze` | 1 |
| `check` | 1 |
| `download` | 1 |
| `center` | 1 |
| `settings` | 1 |
| `close` | 1 |
| `log` | 1 |
| `restart` | 1 |
| `ensure` | 1 |
| `invalidate` | 1 |
| `fetch` | 1 |
| `model` | 1 |
| `end` | 1 |
| `seed` | 1 |
| `flush` | 1 |
| `submit` | 1 |
| `select` | 1 |
| `extract` | 1 |
| `whisper` | 1 |

## Security interpretation

- The `safeHandle` wrapper in `electron/ipcHandlers.ts:32-40` removes any previous handler and registers a new `ipcMain.handle`; it does not centrally validate `event.sender`, `senderFrame`, origin, or window identity.
- The active preload is a broad bridge shared by the inspected launcher, overlay, settings, model-selector, and cropper windows. Per-handler authorization remains necessary.
- A channel's presence in this map is not proof that its caller is reachable or that its inputs are safe. The tags are static indicators only; each handler needs a separate caller/callee and data-flow review.
- Handler-only channels may be internal, dormant, or intentionally unavailable to renderers. Do not expose them just to make the sets match.
- Preload-only channels require whole-repository registration search before being called broken.
- This is a static map, not a completed semantic review of all 4,700+ lines of `ipcHandlers.ts`.
