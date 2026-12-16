#!/usr/bin/env node
"use strict";

// AST-based import/call/IPC evidence extraction. Source files are read-only and never uploaded.
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const ts = require("typescript");

const root = path.resolve(process.env.SOURCE_DIR || "source/natively-source/Natively Source Code");
const commit = process.env.SOURCE_COMMIT || "unknown";
const batchSize = Math.max(1, Math.min(Number(process.env.AST_BATCH_SIZE || 200), 300));
const manifestPath = "AUDIT/FILE_AUDIT_MANIFEST.csv";
const statePath = "state/ast_architecture_state.json";
const reportPath = "reports/ast_architecture_evidence.json";
const markdownPath = "reports/AST_ARCHITECTURE_EVIDENCE.md";
const trackerPath = "AUDIT/MASTER_AUDIT_TRACKER.md";
const maxBytes = 5 * 1024 * 1024;
const suffixes = new Set([".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"]);

function csvRows(input) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < input.length; i++) {
    const ch = input[i];
    if (quoted) {
      if (ch === '"' && input[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"' && field.length === 0) quoted = true;
    else if (ch === ",") { row.push(field); field = ""; }
    else if (ch === "\n") { row.push(field.replace(/\r$/, "")); rows.push(row); row = []; field = ""; }
    else field += ch;
  }
  if (field.length || row.length) { row.push(field.replace(/\r$/, "")); rows.push(row); }
  const header = rows.shift() || [];
  return rows.filter(r => r.some(v => v !== "")).map(r => Object.fromEntries(header.map((h, i) => [h, r[i] || ""])));
}

function sha256(bytes) { return crypto.createHash("sha256").update(bytes).digest("hex"); }
function safeResolve(rel) {
  const full = path.resolve(root, rel);
  if (!full.startsWith(root + path.sep)) throw new Error("path escapes source root");
  return full;
}
function scriptKind(rel) {
  const ext = path.extname(rel).toLowerCase();
  if (ext === ".tsx") return ts.ScriptKind.TSX;
  if (ext === ".jsx") return ts.ScriptKind.JSX;
  if (ext === ".js" || ext === ".mjs" || ext === ".cjs") return ts.ScriptKind.JS;
  return ts.ScriptKind.TS;
}
function lineOf(sf, node) {
  return sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1;
}
function parseOne(row) {
  const rel = row.path;
  const result = { path: rel, source_commit: commit, expected_sha256: row.sha256, status: "PENDING" };
  try {
    const file = safeResolve(rel);
    if (fs.lstatSync(file).isSymbolicLink() || !fs.statSync(file).isFile()) throw new Error("symlink or non-regular file");
    const stat = fs.statSync(file);
    result.bytes = stat.size;
    if (stat.size > maxBytes) { result.status = "AST_SKIPPED_OVERSIZE"; return result; }
    const bytes = fs.readFileSync(file);
    const digest = sha256(bytes);
    result.current_sha256 = digest;
    if (digest !== row.sha256) { result.status = "HASH_MISMATCH_REQUIRES_REINVENTORY"; return result; }
    const source = bytes.toString("utf8");
    const sf = ts.createSourceFile(rel, source, ts.ScriptTarget.Latest, true, scriptKind(rel));
    const imports = [];
    const symbols = [];
    const calls = new Set();
    const ipc = [];
    const sensitive = [];
    const diagnostics = (sf.parseDiagnostics || []).slice(0, 100).map(d => ({
      line: d.start == null ? null : sf.getLineAndCharacterOfPosition(d.start).line + 1,
      code: d.code,
      message: ts.flattenDiagnosticMessageText(d.messageText, " ")
    }));

    function visit(node) {
      if (ts.isImportDeclaration(node) && ts.isStringLiteral(node.moduleSpecifier)) {
        imports.push({ specifier: node.moduleSpecifier.text, line: lineOf(sf, node), kind: "import" });
      } else if (ts.isExportDeclaration(node) && node.moduleSpecifier && ts.isStringLiteral(node.moduleSpecifier)) {
        imports.push({ specifier: node.moduleSpecifier.text, line: lineOf(sf, node), kind: "export" });
      }

      if (ts.isFunctionDeclaration(node) && node.name) symbols.push({ name: node.name.text, kind: "function", line: lineOf(sf, node) });
      else if (ts.isClassDeclaration(node) && node.name) symbols.push({ name: node.name.text, kind: "class", line: lineOf(sf, node) });
      else if (ts.isInterfaceDeclaration(node)) symbols.push({ name: node.name.text, kind: "interface", line: lineOf(sf, node) });
      else if (ts.isTypeAliasDeclaration(node)) symbols.push({ name: node.name.text, kind: "type", line: lineOf(sf, node) });
      else if (ts.isEnumDeclaration(node)) symbols.push({ name: node.name.text, kind: "enum", line: lineOf(sf, node) });
      else if (ts.isMethodDeclaration(node) && node.name) symbols.push({ name: node.name.getText(sf), kind: "method", line: lineOf(sf, node) });
      else if (ts.isVariableDeclaration(node) && node.initializer &&
               (ts.isArrowFunction(node.initializer) || ts.isFunctionExpression(node.initializer)) &&
               ts.isIdentifier(node.name)) {
        symbols.push({ name: node.name.text, kind: "function_variable", line: lineOf(sf, node) });
      }

      if (ts.isCallExpression(node)) {
        const expr = node.expression.getText(sf);
        const leaf = ts.isPropertyAccessExpression(node.expression)
          ? node.expression.name.text
          : (ts.isIdentifier(node.expression) ? node.expression.text : expr);
        if (calls.size < 250) calls.add(leaf);
        const first = node.arguments[0];
        if (/\bipc(Main|Renderer)\s*\./.test(expr) && first && ts.isStringLiteralLike(first)) {
          ipc.push({ api: expr, channel: first.text, line: lineOf(sf, node) });
        }
        if (/\b(BrowserWindow|webContents|exec|execFile|spawn|fork|readFile|writeFile|unlink|rm|fetch|request)\b/.test(expr)) {
          sensitive.push({ api: expr.slice(0, 120), line: lineOf(sf, node) });
        }
      }
      ts.forEachChild(node, visit);
    }
    visit(sf);
    result.status = diagnostics.length ? "AST_PARSED_WITH_SYNTAX_DIAGNOSTICS" : "AST_PARSED";
    result.line_count = source.split(/\r?\n/).length;
    result.imports = imports;
    result.symbols = symbols;
    result.call_names = Array.from(calls).sort();
    result.ipc_references = ipc;
    result.sensitive_api_references = sensitive;
    result.parse_diagnostics = diagnostics;
  } catch (error) {
    result.status = "AST_INSPECTION_ERROR";
    result.error = String(error && error.message || error).slice(0, 500);
  }
  return result;
}

function resolveImport(from, specifier, known) {
  if (!specifier.startsWith(".")) return null;
  const base = path.posix.normalize(path.posix.join(path.posix.dirname(from), specifier));
  const ext = path.posix.extname(base);
  const candidates = [base];
  if (ext) {
    const stem = base.slice(0, -ext.length);
    for (const e of [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"]) candidates.push(stem + e);
  } else {
    for (const e of [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"]) candidates.push(base + e);
    for (const e of [".ts", ".tsx", ".js", ".jsx"]) candidates.push(base + "/index" + e);
  }
  return candidates.find(x => known.has(x)) || null;
}

function main() {
  if (!fs.existsSync(root) || !fs.existsSync(manifestPath)) throw new Error("source checkout or manifest missing");
  const rows = csvRows(fs.readFileSync(manifestPath, "utf8"));
  const eligible = rows.filter(row =>
    row.status === "STATIC_REVIEWED" &&
    suffixes.has(path.extname(row.path).toLowerCase()) &&
    !row.path.split("/").some(p => [".git", "node_modules", "dist", "build", "coverage"].includes(p))
  ).sort((a, b) => a.path.localeCompare(b.path));
  let state = fs.existsSync(statePath) ? JSON.parse(fs.readFileSync(statePath, "utf8")) : {};
  if (state.source_commit !== commit) state = { source_commit: commit, scanner_version: 1, next_index: 0, records: {} };
  const records = Object.assign({}, state.records || {});
  const terminalStatuses = new Set(["AST_PARSED", "AST_PARSED_WITH_SYNTAX_DIAGNOSTICS", "AST_SKIPPED_OVERSIZE", "HASH_MISMATCH_REQUIRES_REINVENTORY"]);
  const pending = eligible.filter(row => {
    const old = records[row.path];
    return !old || old.expected_sha256 !== row.sha256 || old.scanner_version !== 1 || !terminalStatuses.has(old.status);
  });
  const batch = pending.slice(0, batchSize);
  for (const row of batch) {
    const record = parseOne(row);
    record.expected_sha256 = row.sha256;
    record.scanner_version = 1;
    record.reviewed_at = new Date().toISOString();
    records[row.path] = record;
  }

  const known = new Set(eligible.map(row => row.path));
  const symbolIndex = Object.create(null);
  const importEdges = [];
  const unresolvedImports = [];
  const ipcIndex = Object.create(null);
  const callEdges = [];
  for (const [rel, rec] of Object.entries(records)) {
    if (rec.source_commit !== commit || !["AST_PARSED", "AST_PARSED_WITH_SYNTAX_DIAGNOSTICS"].includes(rec.status)) continue;
    for (const sym of rec.symbols || []) (symbolIndex[sym.name] ||= new Set()).add(rel);
    for (const item of rec.imports || []) {
      const target = resolveImport(rel, item.specifier, known);
      if (target) importEdges.push({ from: rel, to: target, specifier: item.specifier, line: item.line });
      else if (item.specifier.startsWith(".")) unresolvedImports.push({ from: rel, ...item });
    }
    for (const item of rec.ipc_references || []) (ipcIndex[item.channel] ||= []).push({ path: rel, ...item });
  }
  for (const [rel, rec] of Object.entries(records)) {
    if (rec.source_commit !== commit || !["AST_PARSED", "AST_PARSED_WITH_SYNTAX_DIAGNOSTICS"].includes(rec.status)) continue;
    for (const name of rec.call_names || []) {
      for (const target of (symbolIndex[name] || [])) {
        if (target !== rel && callEdges.length < 20000) callEdges.push({ from: rel, to: target, symbol_candidate: name });
      }
    }
  }
  const duplicateIpc = Object.create(null);
  for (const [channel, refs] of Object.entries(ipcIndex)) {
    if (refs.filter(x => /ipcMain\.(handle|on|once)/.test(x.api)).length > 1) duplicateIpc[channel] = refs;
  }
  const parsedCount = Object.values(records).filter(x => x.source_commit === commit && ["AST_PARSED", "AST_PARSED_WITH_SYNTAX_DIAGNOSTICS"].includes(x.status)).length;
  const processedCount = Object.values(records).filter(x => x.source_commit === commit && terminalStatuses.has(x.status)).length;
  const blockedCount = Object.values(records).filter(x => x.source_commit === commit && ["AST_SKIPPED_OVERSIZE", "HASH_MISMATCH_REQUIRES_REINVENTORY"].includes(x.status)).length;
  const pendingCount = eligible.length - processedCount;
  const complete = pendingCount === 0;
  const report = {
    source_commit: commit, generated_at_utc: new Date().toISOString(),
    parser: "TypeScript Compiler API 5.9.3", eligible_js_ts_files: eligible.length,
    parsed_files: parsedCount, processed_files: processedCount, blocked_files: blockedCount, pending_files: pendingCount, stage_complete: complete,
    import_edges: importEdges, unresolved_relative_imports: unresolvedImports,
    symbol_count: Object.keys(symbolIndex).length,
    candidate_call_edges: callEdges, ipc_channels: ipcIndex,
    possible_duplicate_ipc_handlers: duplicateIpc,
    limitations: [
      "AST-derived structural evidence, not a semantic security review.",
      "Call edges are name-based candidates and can include false positives/overloads.",
      "Dynamic imports, reflection, runtime-generated calls, and cross-language calls may be missed.",
      "No source code is sent to an external AI service and no source file is modified."
    ]
  };
  fs.mkdirSync(path.dirname(statePath), { recursive: true });
  fs.mkdirSync(path.dirname(reportPath), { recursive: true });
  fs.writeFileSync(statePath, JSON.stringify({
    source_commit: commit, scanner_version: 1, eligible_files: eligible.length,
    parsed_files: parsedCount, processed_files: processedCount, pending_files: pendingCount, next_index: processedCount,
    last_batch_processed: batch.length, last_run_at: new Date().toISOString(),
    complete: complete, records: records
  }, null, 2) + "\n");
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + "\n");
  const md = [
    "# AST architecture evidence",
    "",
    "- Source commit: " + commit,
    "- Parser: TypeScript Compiler API 5.9.3",
    "- Eligible JS/TS files: " + eligible.length,
    "- Parsed files: " + parsedCount,
    "- Processed: " + processedCount,
    "- Blocked for follow-up: " + blockedCount,
    "- Pending: " + pendingCount,
    "- Stage complete: " + complete,
    "- Import edges: " + importEdges.length,
    "- Unresolved relative imports: " + unresolvedImports.length,
    "- Candidate call edges: " + callEdges.length,
    "- IPC channels: " + Object.keys(ipcIndex).length,
    "- Possible duplicate IPC handler channels: " + Object.keys(duplicateIpc).length,
    "",
    "This is AST structural evidence only; it is not semantic review or a final sign-off.",
    ""
  ].join("\n");
  fs.writeFileSync(markdownPath, md);
  if (fs.existsSync(trackerPath)) {
    const prior = fs.readFileSync(trackerPath, "utf8").split("\n## AST architecture evidence\n")[0];
    const section = [
      "", "## AST architecture evidence", "",
      "- Eligible JS/TS files: " + eligible.length,
      "- Parsed files: " + parsedCount,
      "- Processed: " + processedCount,
      "- Blocked for follow-up: " + blockedCount,
      "- Pending: " + pendingCount,
      "- Stage complete: " + complete,
      "- Import edges: " + importEdges.length,
      "- Candidate call edges: " + callEdges.length,
      "- IPC channels: " + Object.keys(ipcIndex).length,
      "- Possible duplicate IPC handler channels: " + Object.keys(duplicateIpc).length,
      "- AST structural evidence only; not semantic review or final sign-off.", ""
    ].join("\n");
    fs.writeFileSync(trackerPath, prior + "\n" + section);
  }
  console.log("ast_parsed=" + parsedCount + "/" + eligible.length + " pending=" + pendingCount + " batch=" + batch.length + " imports=" + importEdges.length + " candidate_calls=" + callEdges.length + " ipc=" + Object.keys(ipcIndex).length);
}
main();
