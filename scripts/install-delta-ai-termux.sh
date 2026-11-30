#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="${DELTA_AI_ROOT:-$HOME/delta-ai}"
[[ -d "$ROOT/.git" ]] || { echo "Repository not found at $ROOT. Set DELTA_AI_ROOT to its location." >&2; exit 1; }
command -v python >/dev/null 2>&1 || { echo "Python is required. Install it with: pkg install python" >&2; exit 1; }
install -d "$PREFIX/bin"
chmod 755 "$ROOT/scripts/delta-ai"
ln -sfn "$ROOT/scripts/delta-ai" "$PREFIX/bin/delta-ai"
case ":$PATH:" in *":$PREFIX/bin:"*) ;; *) echo "Add $PREFIX/bin to PATH if the delta-ai command is not found." ;; esac
printf 'Installed native Termux launcher: %s/bin/delta-ai\n' "$PREFIX"
printf 'Project root: %s\nRun: delta-ai\n' "$ROOT"
