[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$SourcePath,

    [string]$OutputRoot = "reports/local"
)

$ErrorActionPreference = "Stop"

$resolved = Resolve-Path -LiteralPath $SourcePath -ErrorAction Stop
$source = $resolved.Path
if (-not (Test-Path -LiteralPath $source -PathType Container)) {
    throw "SourcePath must be a directory: $source"
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outDir = Join-Path $OutputRoot $stamp
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Get-ToolVersion([string]$Name) {
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if (-not $cmd) { return "NOT_INSTALLED" }
    try {
        $v = & $cmd.Source --version 2>&1
        return (($v | Select-Object -First 1) -join "").Trim()
    } catch {
        return "VERSION_CHECK_FAILED"
    }
}

$gitCommit = "UNKNOWN"
$git = Get-Command git -ErrorAction SilentlyContinue
if ($git) {
    try {
        $gitCommit = (& $git.Source -C $source rev-parse HEAD 2>$null | Select-Object -First 1)
        if (-not $gitCommit) { $gitCommit = "UNKNOWN" }
    } catch { $gitCommit = "UNKNOWN" }
}

$results = @()

$gitleaks = Get-Command gitleaks -ErrorAction SilentlyContinue
if ($gitleaks) {
    $workingTreeReport = Join-Path $outDir "gitleaks-working-tree.json"
    & $gitleaks.Source dir --redact=100 --report-format=json --report-path=$workingTreeReport $source
    $code = $LASTEXITCODE
    $results += [pscustomobject]@{
        tool = "gitleaks-dir"
        exit_code = $code
        status = if ($code -eq 0) { "COMPLETED_NO_FINDINGS_REPORTED" } elseif ($code -eq 1) { "COMPLETED_FINDINGS_OR_POLICY_HIT" } else { "TOOL_ERROR" }
        report = $workingTreeReport
    }

    if (Test-Path -LiteralPath (Join-Path $source ".git")) {
        $historyReport = Join-Path $outDir "gitleaks-git-history.json"
        & $gitleaks.Source git --redact=100 --report-format=json --report-path=$historyReport --log-opts=--all $source
        $code = $LASTEXITCODE
        $results += [pscustomobject]@{
            tool = "gitleaks-git-history"
            exit_code = $code
            status = if ($code -eq 0) { "COMPLETED_NO_FINDINGS_REPORTED" } elseif ($code -eq 1) { "COMPLETED_FINDINGS_OR_POLICY_HIT" } else { "TOOL_ERROR" }
            report = $historyReport
        }
    }
} else {
    $results += [pscustomobject]@{ tool = "gitleaks"; exit_code = $null; status = "SKIPPED_NOT_INSTALLED"; report = $null }
}

$osv = Get-Command osv-scanner -ErrorAction SilentlyContinue
if ($osv) {
    $osvReport = Join-Path $outDir "osv-scanner.json"
    & $osv.Source scan source --recursive --format=json --output-file=$osvReport $source
    $code = $LASTEXITCODE
    $results += [pscustomobject]@{
        tool = "osv-scanner"
        exit_code = $code
        status = if ($code -eq 0) { "COMPLETED" } else { "NONZERO_EXIT_REVIEW_REQUIRED" }
        report = $osvReport
    }
} else {
    $results += [pscustomobject]@{ tool = "osv-scanner"; exit_code = $null; status = "SKIPPED_NOT_INSTALLED"; report = $null }
}

$summary = [ordered]@{
    generated_at = (Get-Date).ToUniversalTime().ToString("o")
    source_path = $source
    source_git_commit = $gitCommit
    source_was_modified = $false
    note = "Read-only scanner runner. Reports are written only under the audit automation repository/output directory."
    tool_versions = [ordered]@{
        gitleaks = Get-ToolVersion "gitleaks"
        osv_scanner = Get-ToolVersion "osv-scanner"
    }
    results = $results
}
$summary | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $outDir "RUN_SUMMARY.json") -Encoding UTF8

Write-Host ""
Write-Host "Local audit checks finished. Review reports in: $outDir"
Write-Host "This runner does not edit the Natively source tree."
Write-Host "A clean tool exit is not proof of a completed semantic audit."
