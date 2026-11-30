# Delta AI

**Delta AI is a local-first Android repair and cybersecurity assistant.** Its primary interface is a native command-line application for Ubuntu and Termux. The core is designed to work offline after installation; internet access is used for source-code updates and optional tool/documentation downloads, not as a runtime dependency.

## Current implementation: CLI foundation v0.1.0

- Dependency-free Python CLI using the Python standard library.
- Local SQLite audit log; no hosted database.
- Read-only platform and optional-tool discovery for ADB, Fastboot, Nmap, Git, and curl.
- Interactive commands: `help`, `status`, `doctor`, `db`, and `exit`.
- JSON diagnostics for reproducible environment reports.
- No API keys, hosted AI services, pretrained model weights, or Node.js requirement.

This is a foundation release, not yet a phone-repair toolkit or vulnerability scanner. It does not execute shell commands or initiate network scans.

## Install and run

Detailed, separate instructions for Ubuntu and native Termux are in [docs/CLI_INSTALL.md](docs/CLI_INSTALL.md).

Quick start from an existing checkout:

```bash
# Ubuntu
bash scripts/install-delta-ai-ubuntu.sh

# Termux (native; run instead of the Ubuntu command)
bash scripts/install-delta-ai-termux.sh
```

Then from any directory:

```bash
delta-ai
```

Verify the installation:

```bash
delta-ai --version
delta-ai --doctor
delta-ai --doctor --json
```

The launcher checks for local Git changes before updating `main`, uses fast-forward-only pulls, and re-executes the refreshed launcher. It never resets or overwrites uncommitted work. For an intentional offline start: `DELTA_AI_SKIP_UPDATE=1 delta-ai`.

## Architecture direction

```text
CLI (Ubuntu / Termux)
        |
Delta AI Core
  |      |       |
Language  Local DB  Policy & Approval
Engine    SQLite   Execution Audit
  |      |       |
Android adapters   Cybersecurity adapters
ADB / Fastboot     Discovery / Analysis
USB bridge         Evidence / Reports
```

A graphical interface may be added later as an optional local client. It will reuse the same core and will not be required to run the system.

## Safety principles

- Every state-changing system operation requires explicit user approval.
- v0.1 runs no arbitrary shell commands and performs no active network scan.
- No FRP bypass, account-lock circumvention, or anti-theft evasion.
- No automatic bootloader unlock, firmware flashing, factory reset, or data wipe.
- Device and network testing must be authorized and scoped.
- PRoot does not automatically grant Android USB-host access; physical OTG support must be tested separately.
- Existing legacy applications and databases are retained while migration is planned and validated.

## Development and tests

```bash
PYTHONPATH=delta-ai-cli python3 -m pytest -q delta-ai-cli/tests
```

See [Product Vision](docs/PRODUCT_VISION.md), [Architecture](docs/ARCHITECTURE.md), [Execution Security](docs/EXECUTION_SECURITY.md), [Roadmap](docs/ROADMAP.md), and [CLI Installation](docs/CLI_INSTALL.md).
