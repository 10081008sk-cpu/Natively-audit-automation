# Natively priority review queue

- Source baseline: e28476ffbeb21698f44a8eaa726e90ba803cc84d
- Manifest records queued: 2922
- Evidence-backed completed dispositions: 106
- Pending semantic/format/human review: 2816

## Priority counts

- P0: 310
- P1: 134
- P2: 29
- P3: 2343

## Priority meaning

- P0: Electron main/preload/IPC/BrowserWindow trust boundary.
- P1: Audio/STT, filesystem/process, network/providers, database/storage.
- P2: Authentication, licensing, credentials, logging and privacy.
- P3: Remaining application, UI, configuration, build and test files.

Priority assignment is path-based triage only; it is not a code review or finding.
A row becomes DONE only when an accepted disposition has an evidence reference and its recorded source commit and SHA-256 match the current manifest.
This file is regenerated from the manifest after each controller batch; it never edits the source repository.
