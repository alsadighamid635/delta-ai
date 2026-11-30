# Delta AI — Development Roadmap

A capability is complete only after its tests pass, installation instructions are reproducible, and platform limitations are documented. Releases are committed to `main` after review and verification.

## v0.1.0 — Local CLI foundation

- Dependency-free Python CLI and interactive command loop.
- Local SQLite audit log.
- Read-only platform and optional-tool discovery.
- Separate installation instructions for Ubuntu and native Termux.
- Safe fast-forward update launcher that refuses dirty working trees.

Acceptance: CLI starts on supported Python, reports version and environment, persists local audit events, and does not execute discovered tools or arbitrary shell commands.

## v0.2 — Platform and capability layer (in progress)

- [x] Initial runtime classification for native Termux, Ubuntu, and Ubuntu under PRoot.
- [x] Distribution, effective UID, root indicator, and inherited Termux-prefix visibility in JSON diagnostics.
- [x] Explicitly report USB access as not tested; do not infer hardware permissions from environment markers.
- [x] Add versioned capability fields to diagnostics (schema version 1).
- [x] Add explicit JSON diagnostics export that refuses to overwrite existing files.
- [ ] Validate detection on native Termux and Ubuntu PRoot installations.
- [x] Add SQLite schema migrations with version tracking and a structured local knowledge schema.
- [x] Add consistent SQLite backup and non-destructive restore to a new file; refuse overwrites.
- [x] Add local knowledge add/list/search/show/delete commands with parameterized SQL and confirmed deletion.
- [ ] Validate the expanded knowledge tests on native Termux and Ubuntu PRoot.\n- [x] Add local knowledge add/list/search/show/delete commands with parameterized SQL and confirmed deletion.\n- [ ] Validate the expanded knowledge tests on native Termux and Ubuntu PRoot.

## v0.3 — USB / OTG discovery

- Research Android USB Host API and Termux USB access options.
- Add a permission-aware device discovery bridge where technically supported.
- Read USB VID/PID and connection mode without claiming chipset details that are not exposed.

## v0.4 — ADB diagnostics

- Detect ADB availability and attached authorized devices.
- Collect bounded, read-only device/build information.
- Parse diagnostic output and produce a local report.

## v0.5 — Fastboot and recovery diagnostics

- Identify supported Fastboot states and safe read-only information.
- Provide model-specific official recovery guidance.
- No automatic unlock, flashing, wipe, or reset.

## v0.6 — Android common-problem knowledge

- Build verified troubleshooting workflows for boot loops, connectivity, storage, app faults, and supported recovery paths.
- Require explicit approval for any state-changing action.

## v0.7 — Cybersecurity assessment engine

- Authorized scope records and asset inventory.
- Offline parsing of saved scan results first; controlled active discovery later.
- Evidence-based findings, severity rationale, and remediation.

## v0.8 — Local language and knowledge engine

- Tokenizer and small language-model experiments from scratch.
- Local training data, checkpoints, and measurable evaluations.
- No pretrained weights or cloud inference dependency.

## v0.9 — Integration and hardening

- Unified reports, backup/restore, compatibility matrix, security review, and optional local GUI client.

## v1.0 — Stable release

- Documented support matrix, installation/update process, tests on physical devices, and verified repair/security workflows.

## Hardware constraint

The initial phone environment uses 32-bit ARM userspace with limited memory. Keep the foundation lightweight and standard-library-first. Heavy frameworks and large model downloads are not suitable assumptions.
