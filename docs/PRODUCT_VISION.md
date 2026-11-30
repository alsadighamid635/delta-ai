# Delta AI — Product Vision

## Product identity

Delta AI is an independent, modular, local-first system focused on Android device diagnostics and repair guidance, defensive cybersecurity assessment, and safe local computer assistance. The primary interface is a CLI for Ubuntu and Termux. An optional local graphical client may be added later; it must reuse the same core and must not be required for operation.

## Core principles

- No paid AI API, hosted vector database, hosted model, or mandatory cloud runtime.
- Local ownership of application state, diagnostic results, knowledge, and reports.
- Internet access is optional at runtime; it is used for updates and downloading selected open-source tools.
- No pretrained model weights are silently included. Language-model research will be a separate, measured local track.
- Portable modules with explicit platform capability detection.
- Every state-changing operation requires the user's explicit approval.
- Data preservation by default; destructive operations are never automatic.
- Security tests must be authorized and limited to a declared scope.

## Product domains

### Android support

Identify connected devices where the operating system and connection mode expose reliable information; diagnose ADB/Fastboot and common connectivity or software issues; build repair guidance from verified, model-specific sources. Support is capability-based, not a promise to support every OEM or chipset.

FRP support is limited to status diagnosis and official account/device-owner recovery. No bypass or anti-theft circumvention is provided. Bootloader unlock, flashing, reset, and data-erasing actions require dedicated warnings and separate approval.

### Cybersecurity

Provide authorized asset discovery, service/version inventory, configuration review, vulnerability evidence, severity rationale, and remediation guidance. Findings must distinguish confirmed vulnerabilities from version hints or unverified indicators.

### Local execution

A future execution bridge will use explicit adapters, bounded argument lists, timeouts, output limits, cancellation, audit records, and approval before each command. v0.1 does not execute operating-system commands.

## Supported environments

Initial development targets Ubuntu 24.04 ARMHF under PRoot and native Termux on Android ARM. Compatibility claims require tests on each environment. Termux, Android USB host, and Ubuntu PRoot are separate permission and device-access contexts; PRoot does not grant USB access automatically.

## Release policy

Every release must include automated tests, installation/update instructions for Ubuntu and Termux, limitations, and reproducible smoke tests. Existing legacy applications and user databases remain preserved until a verified migration plan exists.
