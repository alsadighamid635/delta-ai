# Changelog

## 0.1.0 — CLI foundation

- Added a dependency-free local Python CLI.
- Added interactive help, status, doctor, and local database commands.
- Added SQLite audit-event storage.
- Added read-only detection of platform details and optional tool presence.
- Added native Termux and Ubuntu installation scripts.
- Added safe fast-forward update behaviour that refuses uncommitted local changes and refreshes the launcher before startup.
- Added Python 3.10–3.12 GitHub Actions test workflow.
- Documented local-first CLI architecture, product vision, roadmap, and mandatory approval before every future command execution.

### Limitations

- No Android USB/OTG bridge, ADB/Fastboot operations, active vulnerability scanner, or language model is included yet.
- No external command is executed in this release.
- Physical device compatibility has not been certified.
