# Natively Audit — Hybrid Runbook and Evidence Standard

## 1. Safety boundary

- Source repository: `10081008sk-cpu/Natively-source-code-`
- Source branch: `source-audit-NativelyTrial-1`
- Source root: `natively-source/Natively Source Code/`
- Automation repository: `10081008sk-cpu/Natively-audit-automation`

The Natively application source is read-only during this audit. Do not run formatters, fixers, dependency installers, migrations, build scripts, or tests that write generated files inside the source checkout unless the audit plan explicitly allows a disposable copy. Keep all reports, scanner caches, checkpoints, and notes in this automation repository or a separate temporary directory.

The scheduled GitHub workflow is configured for every six hours. It checks out the source with persisted credentials disabled and writes checkpoint/report state only to this automation repository. A scheduled run is a bounded batch, not a continuously running process.

## 2. One-time Windows setup

1. Install Git for Windows if `git --version` is not recognized:
   ```powershell
   winget install --id Git.Git -e
   ```
   Close and reopen PowerShell, then run `git --version`.

2. Download the Windows x64 release binaries from the official release pages:
   - Gitleaks: https://github.com/gitleaks/gitleaks/releases
   - OSV-Scanner: https://github.com/google/osv-scanner/releases

   Create a user-owned tools folder and add it to your user PATH:
   ```powershell
   $toolDir = Join-Path $env:USERPROFILE "tools\bin"
   New-Item -ItemType Directory -Force $toolDir | Out-Null
   $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
   if (($userPath -split ";") -notcontains $toolDir) {
       $newPath = if ([string]::IsNullOrWhiteSpace($userPath)) { $toolDir } else { "$userPath;$toolDir" }
       [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
   }
   ```
   Download the Windows x64 archive from each official release page, extract the executable into that folder, then close and reopen PowerShell. Do not download binaries from third-party mirror sites.

3. Verify:
   ```powershell
   gitleaks version
   osv-scanner --version
   ```

4. Clone the automation repository:
   ```powershell
   New-Item -ItemType Directory -Force "$env:USERPROFILE\Natively-Audit" | Out-Null
   Set-Location "$env:USERPROFILE\Natively-Audit"
   git clone https://github.com/10081008sk-cpu/Natively-audit-automation.git
   ```

5. Clone the Natively source branch separately:
   ```powershell
   git clone --branch source-audit-NativelyTrial-1 --single-branch https://github.com/10081008sk-cpu/Natively-source-code-.git .\Natively-source-code-
   ```

   If the source checkout already exists, update it without merging:
   ```powershell
   git -C .\Natively-source-code- fetch origin
   git -C .\Natively-source-code- checkout source-audit-NativelyTrial-1
   git -C .\Natively-source-code- pull --ff-only origin source-audit-NativelyTrial-1
   ```

## 3. Run local checks

From the automation repository root, run:

```powershell
Set-Location "$env:USERPROFILE\Natively-Audit\Natively-audit-automation"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
$workspace = Split-Path (Get-Location).Path -Parent
$sourceRoot = Join-Path $workspace "Natively-source-code-\natively-source\Natively Source Code"
.\scripts\run_local_checks.ps1 -SourcePath $sourceRoot
```

The script runs Gitleaks against the working tree and, when the source checkout contains Git metadata, its available Git history. It also runs OSV-Scanner recursively against dependency manifests and lockfiles. Reports are written under a timestamped `reports/local/` directory in the automation repository, not in the Natively source tree.

A Gitleaks finding or OSV vulnerability is a lead for triage, not automatically a confirmed exploitable defect. A missing tool is reported as skipped. Review the exit code and report contents; do not treat a generated report as proof that the scan covered every relevant artifact.

## 4. Cloud workflow

1. Open https://github.com/10081008sk-cpu/Natively-audit-automation/actions.
2. Select **Natively Audit Batch**.
3. Choose **Run workflow** for a manual batch. The default batch size is 40; the supported input range is 1–200.
4. For the six-hour scheduled run, no manual prompt is required. GitHub can delay scheduled jobs, so inspect the run history rather than assuming an exact start time.
5. Open the run and verify all steps succeeded, especially **Checkout Natively source read-only**, **Run bounded static batch**, **Commit checkpoint and reports**, and **Upload batch reports**.
6. Review `reports/LATEST_RUN.md`, `reports/static_findings.json`, and `state/audit_state.json` in this repository. Download the run artifact for a point-in-time copy.
7. For the additional Semgrep pass, open **Natively Semgrep Security Scan** in Actions and choose **Run workflow**. It also runs weekly on Monday. Download the `natively-semgrep-*` artifact and record its source commit alongside the findings. This workflow has read-only repository permissions and does not commit reports.

## 5. Evidence standard — what counts as audited

A file must not be marked `AUDITED` merely because it was inventoried, hashed, parsed, or scanned by a tool.

For each audited file or tightly defined file group, record:

- exact source commit SHA;
- repository-relative path;
- file SHA-256 at review time;
- reviewer and review date;
- exact line ranges, symbols, and relevant callers/callees inspected;
- security/behavior question being tested;
- evidence supporting the conclusion;
- tests or reproduction steps run, including exact commands and exit codes;
- findings with severity, confidence, exploitability rationale, and affected trust boundary;
- unresolved dependencies, missing context, or blocked checks;
- disposition: `CONFIRMED`, `FALSE_POSITIVE`, `NEEDS_VALIDATION`, or `BLOCKED`.

Use these statuses consistently:

- `NOT_STARTED`: no substantive review.
- `INVENTORIED`: path and hash recorded only.
- `STATIC_REVIEWED`: deterministic scanner processed the file.
- `AI_REVIEWED`: semantic review performed, but independent validation may remain.
- `HUMAN_VERIFIED`: evidence and conclusions independently checked.
- `BLOCKED`: review could not be completed; explain why.
- `AUDITED`: all required review and evidence gates for that file/group are complete.

A file can be `AUDITED` with a documented finding; audit completion does not mean defect-free.

## 6. Required audit gates

Track these separately; do not collapse them into one percentage:

1. **Inventory coverage** — all tracked source paths reconciled against the exact commit.
2. **Semantic review coverage** — files/functions read and cross-file callers/callees traced.
3. **Security review** — Electron main/preload/IPC, sender validation, filesystem boundaries, navigation, secrets, process execution, network/SSRF, logging/redaction, native module loading.
4. **Dependency review** — lockfiles identified, dependency tree/SBOM captured, known vulnerabilities triaged.
5. **Test evidence** — relevant unit, integration, and E2E tests run in a controlled environment; source checkout remains unchanged.
6. **Runtime/performance evidence** — launch, overlay, audio/STT, provider lifecycle, resource use, and failure/recovery behavior measured where relevant.
7. **Final reconciliation** — every finding tied to current code and commit; stale reports revalidated; no unsupported completion percentage.

Report each gate as `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, or `COMPLETE`, with evidence links and a timestamp.

## 7. Repeatable run cycle

At the start of every review session:

1. Read this runbook and the current automation checkpoint.
2. Read the current Natively branch HEAD and compare it with the checkpoint's `source_commit`.
3. If the source commit changed, start a new evidence baseline; never reuse old file hashes or mark old reviews current without revalidation.
4. Read the latest batch report and scanner artifacts.
5. Choose the next unreviewed high-risk file/group; prioritize trust boundaries and call chains, not just file order.
6. Review the implementation and all relevant callers/callees. Record exact line numbers and commit SHA.
7. Run only the relevant tests in a disposable working copy or controlled environment.
8. Record findings and evidence in the automation/audit records. Do not change Natively application source.
9. Update status only when its evidence gate is satisfied. Keep blocked files visible.
10. At the end, record the next exact file/group and the reason it is next.

## 8. Interpreting progress

Keep separate counts for:

- inventory paths reconciled / total;
- files static-reviewed / total;
- files semantically reviewed / total;
- files human-verified / total;
- blocked files / total;
- completed audit gates / total.

Do not calculate a single overall completion percentage unless the weighting method is explicitly documented. In particular, the scanner's `STATIC_REVIEWED` count is not semantic audit coverage and is not an audit-completion percentage.
