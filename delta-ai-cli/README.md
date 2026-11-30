# Delta AI CLI v0.1.0 foundation / v0.2 development

The interactive CLI, prompts, command names, and documentation are English-only for consistent display in Termux and Ubuntu.

Delta AI is a local-first CLI built with the Python standard library and SQLite. It does not require API keys, hosted services, model weights, or network access at runtime.

## Run from a checkout

```bash
python3 -m delta_ai_cli --version
PYTHONPATH=delta-ai-cli python3 -m delta_ai_cli
PYTHONPATH=delta-ai-cli python3 -m delta_ai_cli --doctor --json
```

## Current foundation

- Interactive commands: `help`, `status`, `doctor`, `db`, `exit`.
- Read-only discovery of optional tools (`adb`, `fastboot`, `nmap`, `git`, `curl`). Detected tools are never invoked.
- Local SQLite audit log under `~/.local/share/delta-ai` or `DELTA_AI_DATA_DIR`.
- Versioned JSON diagnostics schema (currently schema version 1).
- Explicit diagnostics export using `delta-ai --doctor --export-diagnostics PATH`. The destination must not already exist; parent directories are not created.

## v0.2 platform detection work

The development on `main` identifies native Termux, Ubuntu, and Ubuntu under PRoot, including distribution, effective UID, root status, and inherited visibility of the Termux prefix.

The JSON report separates detected tool paths from actual capabilities. External tool execution remains disabled, and USB access remains `not_tested`. These are environment indicators, not proof of device permissions. A Termux path inherited inside PRoot does not mean the process has native Termux device access.

## Safety boundary

The CLI does not execute shell commands, connect to phones, scan networks, unlock bootloaders, flash firmware, erase data, or bypass device protections. Diagnostics export refuses to overwrite existing files. Future device and execution adapters require explicit scope, bounded operations, tests, and user approval.

## Compatibility

Python 3.10 or newer is required. The implementation remains standard-library-first for ARMHF compatibility. USB/OTG access is never inferred from running inside Termux or PRoot.

## Tests

From the repository root:

```bash
PYTHONPATH=delta-ai-cli python3 -m pytest -q delta-ai-cli/tests
```


## Local database safety (v0.2 work)

SQLite schema migrations use `PRAGMA user_version` and run automatically when the local database is opened. The current schema version is 2 and includes the audit log plus a structured local knowledge store (`knowledge_items`, `knowledge_sources`, `knowledge_tags`, and their relationship table). New knowledge records are not populated automatically; source trust defaults to `unverified`.

Interactive database commands:

- `db status` — show the active database path and audit-event count.
- `db backup "PATH"` — create a consistent SQLite backup using SQLite's backup API.
- `db restore "BACKUP_PATH" "NEW_DATABASE_PATH"` — validate and restore into a new file.

Backup and restore refuse to overwrite existing paths. Restore never replaces the active database; it creates a separate database file for inspection and deliberate use. The destination directory must already exist. The data directory is restricted to owner-only access where supported (0700), and database/backup files are created owner-readable and writable only (0600). Keep backups in a private location because they may contain local audit and knowledge data.


## Local knowledge management

Knowledge records are stored only in the local SQLite database. No cloud service or model API is used.

Interactive commands:

- `knowledge add "TITLE" "CONTENT" [TYPE]` — add a note (type defaults to `note`).
- `knowledge list [LIMIT]` — list newest records (default 20; maximum 100).
- `knowledge search "QUERY"` — literal substring search in titles and content.
- `knowledge show ID` — display one complete record.
- `knowledge delete ID` — request an explicit yes/no confirmation before deletion.

Titles and content must not be empty. Titles are limited to 200 characters and content to 100,000 characters. SQL values are parameterized, search wildcard characters are treated literally, and add/delete operations are recorded in the local audit log. The initial interface does not yet edit records or attach source metadata and tags.
