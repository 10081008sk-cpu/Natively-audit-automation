# Feature / refactor / removal impact record

> Copy this file for each proposed feature, refactor, or deletion. Complete the evidence before implementation. Do not treat inferred relationships as verified.

## Request
- Change ID / title:
- Requested behavior or removal:
- Reason / expected user benefit:
- Target source branch and commit:
- Related issue / design:

## Existing behavior and ownership
- Current entry point(s):
- Owning module/service:
- Current execution/data flow:
- Existing settings, flags, persistence, or user data involved:
- Existing tests and their coverage:

## Files and dependency impact
| Path | Current responsibility | Change required? | Evidence (symbol + line) | Confidence (VERIFIED / INFERRED) |
|---|---|---|---|---|
| | | | | |

### Callers, consumers, and contracts
- Direct callers:
- Indirect callers / dynamic references:
- IPC/API/event/config contracts:
- Native modules / external providers:
- Build, packaging, release, and migration references:

## Addition / replacement design
- Proposed design:
- Reused abstractions:
- New files / APIs / IPC channels (justify each):
- Error, retry, cancellation, and shutdown behavior:
- Security and privacy implications:
- Performance / memory / disk impact:
- Compatibility and migration plan:

## Removal safety (required when deleting or deprecating code)
- All imports/exports and dynamic loads searched:
- All IPC/event/string references searched:
- All config/settings/build/package references searched:
- All callers and lifecycle cleanup paths traced:
- Replacement path confirmed:
- User data / migration / rollback impact:
- Dead-code claim evidence:
- Remaining uncertainty:

## Validation plan and results
- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E/UI tests
- [ ] Typecheck and lint
- [ ] Security/privacy regression tests
- [ ] Native module and platform-specific tests
- [ ] Packaging / installer / upgrade tests
- [ ] Manual behavior checks
- Results and exact commands:
- Tests not run and why:

## Review and release gates
- [ ] Source hash and commit recorded
- [ ] Per-file reviews updated for changed files
- [ ] Architecture/dependency map regenerated
- [ ] Findings and roadmap reconciled
- [ ] Independent review completed
- [ ] Rollback plan documented
- Approval / sign-off:
