#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="${DELTA_AI_ROOT:-/root/delta-ai}"
[[ -d "$ROOT/.git" ]] || { echo "Git repository not found at $ROOT. Set DELTA_AI_ROOT." >&2; exit 1; }
[[ -d "$ROOT/delta-ai-cli/delta_ai_cli" ]] || { echo "Delta AI CLI package is missing." >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Install Python 3 first: apt update && apt install -y python3 git" >&2; exit 1; }
chmod 755 "$ROOT/scripts/delta-ai"
if [[ -w /usr/local/bin ]]; then DEST=/usr/local/bin; else DEST="$HOME/.local/bin"; fi
install -d "$DEST"
ln -sfn "$ROOT/scripts/delta-ai" "$DEST/delta-ai"
printf 'Installed: %s/delta-ai\n' "$DEST"
printf 'Project root: %s\nRun: delta-ai\n' "$ROOT"
if [[ "$DEST" == "$HOME/.local/bin" ]]; then
  case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add this to your shell profile: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;; esac
fi
