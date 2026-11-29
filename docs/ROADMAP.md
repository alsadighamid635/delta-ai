# Delta AI — Development Roadmap

This roadmap is capability-based. A phase is complete only after its acceptance tests pass and its setup instructions are reproducible.

## Foundation — v0.1

- Audit the existing CLI, web backend, frontend, dependencies, and stored data.
- Establish product, architecture, and execution-security contracts.
- Create a clean local-first application core and versioned API.
- Add SQLite schema migrations and FTS5 knowledge retrieval.
- Keep legacy services available for reference until replacements are validated.
- Add automated tests and a documented local smoke test.

Acceptance: application starts without cloud API keys; health endpoint works; local knowledge can be searched; existing data is not altered.

## Cybersecurity workspace — v0.2

- Organize cybersecurity knowledge by topic, risk, source, and date.
- Add local import, validation, deduplication, and export.
- Provide source-aware search and structured analysis templates.
- Add defensive workflows for host, network, web, and configuration review.

Acceptance: answers distinguish sourced facts from general explanation and clearly state uncertainty.

## Analysis engine — v0.3

- Introduce tool adapters and typed result objects.
- Parse and normalize user-provided scan outputs and logs.
- Produce reproducible findings with evidence, severity rationale, and remediation.
- Add authorization and scope records for active testing workflows.

Acceptance: analysis can run on saved sample data without launching network activity.

## Delta Terminal Bridge — v0.4

- Separate Termux bridge process and authenticated local pairing.
- Add explicit Termux and Ubuntu proot runners.
- Start with allowlisted read-only diagnostics only.
- Add audit logs, cancellation, timeouts, output limits, and security tests.

Acceptance: no arbitrary shell execution; unsupported or unsafe requests are rejected.

## Multi-step assistant — v0.5

- Add bounded task planning and tool selection.
- Require approval for any operation that changes system state.
- Add recovery and retry policies with strict step limits.

Acceptance: every step is visible, explainable, and auditable.

## Local language research — v0.6+

- Build a tokenizer and small language-model experiments from scratch.
- Keep training data, checkpoints, and evaluation local and documented.
- Benchmark memory, storage, and latency on supported hardware.
- Do not claim general-purpose reasoning until measured evaluations justify it.

## Product hardening — v1.0

- Stable desktop/mobile PWA.
- Documented backup, restore, update, and migration processes.
- Accessibility, security review, automated tests, and installation guide.
- Optional native clients and optional hosted deployment adapters.

## Current hardware note

The current development phone runs a 32-bit ARM userspace with limited memory. The first release must therefore avoid heavy ML frameworks and large model downloads. The architecture remains portable to 64-bit ARM and desktop systems, but support claims require testing on each target.
