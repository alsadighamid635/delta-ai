# Delta AI CLI — installation and testing

Current target: v0.1.0. The CLI foundation uses Python's standard library and SQLite only.

## Ubuntu 24.04 (including ARMHF PRoot)

From the repository checkout:

```bash
cd /root/delta-ai
bash scripts/install-delta-ai-ubuntu.sh
```

Then run from any directory:

```bash
delta-ai
```

The installer creates `/usr/local/bin/delta-ai` when writable, otherwise `$HOME/.local/bin/delta-ai`. Ensure `$HOME/.local/bin` is on `PATH` if that fallback is used.

## Termux (native, without entering PRoot)

Install the basic packages once:

```bash
pkg update
pkg install git python
```

Clone the repository if it is not already present:

```bash
git clone https://github.com/alsadighamid635/delta-ai.git "$HOME/delta-ai"
```

If it already exists, do not clone again; enter the existing checkout. Then:

```bash
cd "$HOME/delta-ai"
bash scripts/install-delta-ai-termux.sh
```

Run `delta-ai` from any Termux directory. Native Termux and Ubuntu PRoot are separate installations and may have separate Python environments and device permissions.

## First verification

```bash
delta-ai --version
delta-ai --doctor
delta-ai --doctor --json
```

Expected version: `Delta AI 0.1.0`. The doctor report lists platform details and whether optional executables are present. It does not execute ADB, Fastboot, Nmap, or other discovered tools.

## Update behaviour

The launcher checks that the checkout has no uncommitted changes, then fast-forwards `main`. It never stashes, resets, or overwrites local edits. If local changes exist, it stops and asks you to review them. For a deliberate offline run, use `DELTA_AI_SKIP_UPDATE=1 delta-ai`.

After pulling an update, the launcher re-executes the updated launcher before starting Python so the running entry point is the latest committed version.

## Data location

Default: `~/.local/share/delta-ai/delta-ai-cli.sqlite3`. Override with `DELTA_AI_DATA_DIR`. The database is local and is not committed to Git.

## Limitations

- A successful CLI startup is not proof of physical USB/OTG, ADB, or Fastboot compatibility.
- PRoot does not automatically grant Android USB-host access.
- v0.1 is a diagnostics and local-state foundation, not yet a phone repair or vulnerability scanner.
