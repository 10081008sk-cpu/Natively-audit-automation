# Free Audit Tooling — Roles and Limitations

Use tools as independent evidence sources. No scanner proves the application is secure.

| Tool | Primary role | Where to run | Important limitation |
|---|---|---|---|
| Existing GitHub Actions batch | Resumable source inventory, hashes, conservative pattern indicators | GitHub cloud | Not semantic review; current rules are heuristics only |
| Gitleaks | Secret-pattern detection in files and Git history | Local Windows and/or cloud | Findings need verification; redact output and never publish raw secrets |
| OSV-Scanner | Known dependency vulnerabilities from manifests, lockfiles, and SBOMs | Local Windows and/or cloud | Depends on available lockfiles/SBOMs and ecosystem support; missing lockfiles reduce coverage |
| Semgrep Community rules | Static application-security patterns for supported languages | Cloud runner or supported local environment | Rule coverage and language/framework semantics are incomplete; findings require triage |
| Graphify | Architecture/dependency relationship exploration | Local/cloud | Graph edges and inferred links are navigation aids, not proof of runtime behavior |
| Repomix | Consolidated source snapshot for AI-assisted review | Local | Snapshot can include backups/generated files and can become stale; always anchor conclusions to source commit and paths |
| Manual/AI semantic review | Cross-file reasoning, trust-boundary and lifecycle analysis | Review session | Must cite exact source lines and be independently validated for high-impact findings |
| Tests and runtime checks | Validate behavior and regressions | Controlled Windows test environment | Passing tests cover only tested scenarios |

## Free-first recommendation

1. Keep the existing six-hour GitHub Actions inventory/checkpoint job.
2. Use Gitleaks and OSV-Scanner for local dependency/secret checks and retain their reports under the automation repository.
3. Add Semgrep Community rules as a separate static-analysis pass after reviewing its configuration and report privacy.
4. Use Graphify/Repomix as navigation aids only. Exclude or clearly label backups, generated artifacts, and historical reports in each snapshot.
5. Perform semantic review in small, traceable modules, then validate important findings with tests or reproduction evidence.

## Data handling

- Do not add API keys, provider credentials, tokens, or local environment files to the automation repository.
- Gitleaks reports must use full redaction. Never paste raw secret values into issues, logs, or audit notes.
- Keep source checkout read-only. Store scanner outputs outside the Natively source root.
- Before connecting any hosted scanner, check repository visibility, data retention, and whether source contents are uploaded to that provider.
- Pin third-party GitHub Actions to reviewed commit SHAs before relying on them in a security-critical pipeline.
