# Delta AI CLI v0.1.0 foundation / v0.2 development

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
