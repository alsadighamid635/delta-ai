# Delta AI — Execution and Terminal Security

## Security boundary

Natural-language requests, retrieved documents, uploaded files, command output, and terminal logs are untrusted data. None may override policy or become executable instructions by themselves.

The language engine must never execute arbitrary shell strings. All execution is delegated to a narrow, local execution engine with environment-specific adapters.

## Mandatory approval rule

**Every command execution requires explicit user approval**, including read-only diagnostics. Before execution, show the exact executable and arguments, target environment, working directory, purpose, expected effect, risk level, and any data exposure. Approval applies only to that exact operation; changing an argument or target requires a new approval.

## Command model

Represent each operation as a structured command specification, not a shell command string:

- environment: `termux` or `ubuntu-proot`
- executable: exact allowlisted executable
- args: validated argument array
- working directory: approved directory only
- timeout and output limits
- risk category and approval record

Use process APIs that pass an executable and argument array without invoking a shell. Reject unknown executables and unsupported argument combinations. Validate paths after canonicalization and prevent path traversal and symlink escapes.

## Default restrictions

- No unrestricted shell, pipelines, redirections, background jobs, or arbitrary scripts.
- No automatic package installation or configuration changes.
- No automatic deletion, reset, firmware flashing, bootloader unlock, or data wipe.
- No FRP bypass, account-lock circumvention, or anti-theft evasion.
- No public network listener or remote command endpoint in the initial CLI.
- Network scans require a declared authorized scope and a separate approval.
- proot is a compatibility environment, not a complete security sandbox.

## Audit and resource limits

Record timestamp, environment, exact executable and arguments, approval decision, exit code, duration, and bounded output metadata. Redact secrets and avoid storing unnecessary personal data. Enforce timeouts, output limits, concurrency limits, cancellation, and process cleanup.

## v0.1 boundary

The v0.1 CLI performs only built-in read-only environment reporting and local SQLite audit logging. It does not execute external programs, invoke ADB/Fastboot/Nmap, scan networks, modify device state, or alter user files outside its own data directory.

## Required security tests

Test approval enforcement, argument injection, shell metacharacters, path traversal, symlink escapes, timeout handling, output truncation, cancellation, environment selection, audit integrity, and untrusted output handling before enabling the execution engine.
