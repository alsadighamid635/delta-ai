# Delta AI — Target Architecture

## Overview

Delta AI is a local-first CLI application for Ubuntu and native Termux. Its core owns policy, local data, diagnostics, knowledge, and future language/device/security adapters. An optional local GUI may be added later as another client; it is not required to run the system.

```text
       Ubuntu CLI       Termux CLI       Optional local GUI
            \              |                  /
             +-------- Delta AI Core --------+
                         |       |
                  Local SQLite  Policy
                         |       |
                 Knowledge / Language
                         |       |
              +----------+-----------+
              |                      |
        Android adapters       Cybersecurity adapters
        USB / ADB / Fastboot   Discovery / Analysis
              |                      |
        Approval + Audit      Scope + Evidence + Reports
```

## Components

### 1. CLI client

The primary entry point is `delta-ai`. It is a thin launcher for the Python package in `delta-ai-cli/delta_ai_cli`. The launcher checks for a clean working tree, fast-forwards `main`, and re-executes the updated launcher before starting the application. It never resets or overwrites local changes.

### 2. Core and platform layer

Keep operating-system detection, platform capabilities, command policy, and domain logic separate. Termux, Ubuntu PRoot, and Android host permissions are distinct environments. Never infer that a tool or device interface is available merely because a command exists on another environment.

### 3. Domain adapters

Separate modules will be added for Android USB/OTG discovery, ADB, Fastboot, recovery diagnostics, cybersecurity asset discovery, vulnerability evidence parsing, and report generation. Adapters must expose typed results and explicit capability/permission failures.

### 4. Storage

SQLite is the first local database. Use versioned schema migrations, transactions, backups, and restore tests. User databases and legacy application data must remain untouched until a migration is separately tested against copies.

### 5. Language engine

The language layer is replaceable. Start with deterministic routing, curated local knowledge, and transparent templates. Train tokenizer and small language-model experiments from scratch as a separate research track. Do not silently use pretrained weights or hosted inference.

### 6. Execution engine

The future execution engine will run exact structured commands through environment-specific adapters. It must show the exact command, purpose, arguments, risk, and expected impact; require explicit approval before every command; stream output; and record the result. It must not pass untrusted natural-language text to a shell.

## Portability

- Ubuntu 24.04 ARMHF PRoot is an initial target.
- Native Termux is a separate target and installation.
- 64-bit ARM and desktop Linux may be added after tests.
- Physical USB/OTG access requires Android-side permission and device testing; PRoot alone does not grant it.

## Architecture rules

1. Core operation must not require a network connection or cloud API key.
2. No arbitrary shell strings from the language layer.
3. Explicit user approval is required before every command execution.
4. No destructive or data-erasing operation is automatic.
5. No FRP bypass or anti-theft circumvention.
6. No unverified vulnerability claim; preserve evidence and uncertainty.
7. No destructive database migration without backup and restore verification.
8. GUI remains optional and must reuse the same local core.
