# Dependency audit triage — 2026-12-16

## Scan identity

- Workflow: [Natively Source Validation run #1](https://github.com/10081008sk-cpu/Natively-audit-automation/actions/runs/49804694546)
- Approved source commit: `e28476ffbeb21698f44a8eaa726e90ba803cc84d`
- npm lockfile: version 3; Git blob SHA `23d849b0ae09df472accc22cd03ad49cf55729a2`.
- npm audit covered the full lockfile tree (including development dependencies).
- No dependency upgrades, lockfile edits, or source repairs were performed.

## npm audit

<badge color="danger">80 vulnerable package entries</badge>

| Severity | Count |
|---|---:|
| Critical | 2 |
| High | 17 |
| Moderate | 61 |
| Total | **80** |

### Critical packages

1. **`cross-spawn@7.0.6`** — transitive dependency. npm audit reports Windows command/argument injection advisories:
   - GHSA-ghv9-86vm-4v8m
   - GHSA-m6qr-m48x-3xhh
   - GHSA-w3gc-668g-rf8f

2. **`tar`** — multiple locked copies, including top-level `tar@7.5.22` and nested `tar@6.2.1`. The audit database reports hardlink/symlink path traversal, archive extraction escapes, arbitrary file read/write, and denial-of-service advisories. The reported remediation path includes updating `electron-builder`; do not apply it blindly.

### High direct dependencies

| Package | Locked version | Dependency type | Audit note |
|---|---:|---|---|
| `electron-builder` | 25.1.0 | Development | High; audit fix metadata proposes 26.18.0, a major-version change |
| `vite` | 5.4.21 | Development | High; audit fix metadata proposes 8.4.4, a major-version change |
| `ws` | 8.22.1 | Runtime | High; a compatible fix is reported as available |

### Other direct vulnerable dependencies

| Package | Locked version | Audit severity | Fix status |
|---|---:|---|---|
| `@typescript-eslint/eslint-plugin` | 6.15.0 | Moderate | Reported fix 8.76.0; major upgrade |
| `@typescript-eslint/parser` | 6.15.0 | Moderate | Reported fix 8.76.0; major upgrade |
| `electron-updater` | 6.8.11 | Moderate | Audit metadata suggests 6.6.8; verify affected range before any change |
| `react-code-blocks` | 0.1.6 | Moderate | No fix reported |
| `react-syntax-highlighter` | 15.6.6 | Moderate | No fix reported |
| `tap` | 19.2.5 | Moderate | Reported fix 21.8.2; major upgrade |
| `whisper-node` | 1.1.1 | Moderate | No fix reported |

The full audit includes development dependencies. A production-only `npm audit --omit=dev` has **not yet run**; it is required before deciding which findings affect the shipped runtime. Some fix suggestions are major upgrades or appear inconsistent with the locked version and must be checked against the individual advisories.

## Rust `Cargo.lock` audit

Cargo audit reported **24 RustSec vulnerability advisories across 8 crate names**. The report did not provide CVSS scores for these entries; severity and exploitability must be established by tracing actual crate use.

| Crate and locked version | Advisory count | Main advisory themes |
|---|---:|---|
| `bytes@1.11.0` | 1 | Integer overflow in `BytesMut::reserve` |
| `h2@0.4.13` | 1 | Unbounded empty DATA frames / resource exhaustion |
| `openssl@0.10.75` | 7 | Buffer overflows, out-of-bounds reads, callback-length handling |
| `ringbuf@0.4.8` | 1 | Double-free/use-after-free when `Drop` panics in consumer operations |
| `rustls@0.23.37` | 4 | Certificate decompression memory use, handshake downgrade, TLS secret exposure in Debug, TLS 1.3 boundary validation |
| `rustls-webpki@0.103.9` | 5 | Certificate name constraints, CRL handling, reachable panic, distrusted intermediate acceptance |
| `serde_json@1.0.149` | 3 | Map-key error handling, RawValue validation, stack overflow on untrusted input |
| `url@2.5.8` | 1 | Stack overflow with nested `blob:` URLs |

Additional Cargo audit warnings (separate from the 24 vulnerability entries):

- `pin-utils@0.1.0`: unmaintained.
- `anyhow@1.0.100`: reported unsoundness in `Error::downcast_mut()`.
- `rand@0.8.5`: conditional unsoundness involving custom logging and RNG use.
- `rustix@1.1.3`: unsound zero-length xattr buffer handling.
- `tokio@1.49.0`: reported I/O-safety issue in `AsyncFd` constructors.
- `pin-project-lite@0.2.16`: yanked release.

## Required follow-up

1. Run `npm audit --omit=dev` and keep its JSON report separately from the full-tree audit.
2. Trace `cross-spawn` and `tar` into the actual build/packaging commands before assigning runtime exploitability.
3. Review `ws` usage and whether untrusted peers can reach the affected WebSocket code.
4. Review Rust TLS/certificate-verification paths first, then `ringbuf` audio paths and untrusted JSON parsing.
5. Plan compatible upgrades only after the source audit and regression baseline are complete. Do not run `npm audit fix`, `cargo update`, or automatic dependency repair during this read-only audit.
