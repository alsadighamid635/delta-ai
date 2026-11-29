# Delta AI — Execution and Terminal Security

## Security boundary

Chat text is untrusted input. Retrieved documents, uploaded files, command output, and terminal logs are also untrusted data. None of these sources may override application policy or become executable instructions by themselves.

The web application must never execute arbitrary shell strings. Device execution is delegated to the separate Delta Terminal Bridge.

## Bridge defaults

- Listen on 127.0.0.1 only.
- Generate a high-entropy local pairing secret on the device; never commit it or send it to a hosted service.
- Require authentication on every request.
- Validate Host and Origin where applicable and reject cross-origin browser requests.
- Do not enable CORS wildcard access.
- Do not expose the bridge through a public tunnel or public interface.
- Use request size limits, strict schemas, rate limits, timeouts, and bounded output.
- Keep an append-only local audit record with timestamp, selected environment, executable, arguments, exit code, duration, and truncation indicators. Avoid logging secrets or full sensitive file contents.

## Command model

Represent each operation as a structured command specification, not a shell command string:

- environment: `termux` or `ubuntu-proot`
- executable: exact allowlisted executable
- args: validated argument array
- working directory: approved directory only
- timeout: bounded by policy
- output limit: bounded by policy
- risk category and approval requirement

Use process APIs that pass an executable and argument array without invoking a shell. Reject shell metacharacters and unknown executables. Validate paths after canonicalization and prevent path traversal and symlink escapes.

## Permission tiers

### Tier 0 — safe read-only diagnostics

May run automatically only when the exact operation and arguments are on the allowlist. Examples include selected system-version, disk-usage, and directory-listing diagnostics with bounded paths.

### Tier 1 — local changes

Installing packages, editing configuration, creating files, changing permissions, and similar operations require a clear preview and explicit user approval for that operation.

### Tier 2 — destructive or privileged actions

Deletion, recursive changes, privilege escalation, credential access, firewall changes, and other high-impact actions are denied by default or require a separate high-friction approval flow. Root access is not part of the initial MVP.

Network scanning and other security tools require the user to establish authorization and scope. The bridge must not infer permission from a natural-language request alone.

## Resource limits

The initial bridge must enforce:
- Per-command timeout.
- Maximum stdout and stderr bytes.
- Maximum concurrent processes.
- Maximum agent steps and retries.
- Approved working directories.
- Environment-specific executable allowlists.
- Cancellation and process cleanup.

proot is a compatibility environment, not a complete security sandbox. Do not claim that it isolates hostile commands from the Android device.

## MVP execution scope

The first bridge release is read-only and limited to known diagnostics. Package installation, file modification, arbitrary scripts, pipelines, redirections, background jobs, and unrestricted interactive shells are out of scope until explicit approval and isolation designs are implemented.

## Testing requirements

Test authentication failures, invalid origins, command allowlist bypasses, argument injection, path traversal, symlink escapes, timeouts, output truncation, cancellation, environment selection, audit logging, and approval enforcement. Include dry-run tests and ensure untrusted command output cannot modify the policy.
