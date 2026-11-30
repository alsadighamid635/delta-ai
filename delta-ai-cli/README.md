# Delta AI CLI v0.1.0

The first local CLI foundation. It uses only the Python standard library and SQLite; it does not require API keys, hosted services, model weights, Node.js, or network access after installation.

## Run from a checkout

```bash
python3 -m delta_ai_cli --version
PYTHONPATH=delta-ai-cli python3 -m delta_ai_cli
PYTHONPATH=delta-ai-cli python3 -m delta_ai_cli --doctor --json
```

## Included in v0.1

- Interactive command loop: `help`, `status`, `doctor`, `db`, `exit`.
- Read-only host and optional-tool discovery (`adb`, `fastboot`, `nmap`, `git`, `curl`). The tools are detected, never invoked.
- Local SQLite audit log under `~/.local/share/delta-ai` or `DELTA_AI_DATA_DIR`.
- JSON diagnostics for reproducible support reports.

## Safety boundary

This release does not run shell commands, connect to phones, scan networks, unlock bootloaders, flash firmware, erase data, or bypass device protections. Those capabilities require dedicated adapters, explicit scope, tests, and user approval in later releases.

## Compatibility

Python 3.10 or newer is required. The code intentionally uses the standard library to keep the first release small and suitable for ARMHF where a compatible Python runtime is available. USB/OTG access is not inferred from running inside Termux or PRoot.

## Tests

From the repository root:

```bash
PYTHONPATH=delta-ai-cli python3 -m pytest -q delta-ai-cli/tests
```
