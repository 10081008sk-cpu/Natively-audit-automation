# Enable the AI semantic review stage

1. Open the automation repository Settings → Secrets and variables → Actions.
2. Under Repository secrets, choose New repository secret.
3. Name it exactly `OPENAI_API_KEY`.
4. Paste an API key created in your OpenAI API account and save it. Never paste the key into chat, commit it, or place it in workflow YAML.
5. Review and merge pull request #4. The semantic stage will then run in subsequent audit batches.
6. Check each run for `AI semantic review complete=...` and inspect `AUDIT/FILE_REVIEWS/` plus `state/semantic_review_state.json`.

The stage uses the OpenAI Responses API with `store:false`, model `gpt-4.1-mini`, and up to five files per run. API usage may incur charges. Keep a spending limit in your API account. Missing secret skips semantic review without stopping existing static stages.

25+ completed reviews per hour is a target, not a guarantee. Large, binary, failed, or context-incomplete files are not counted as completed. Runtime validation and human review remain separate.