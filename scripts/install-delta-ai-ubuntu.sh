#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="${DELTA_AI_ROOT:-/root/delta-ai}"
[[ -d "$ROOT/.git" ]] || { echo "Git repository not found at $ROOT. Set DELTA_AI_ROOT." >&2; exit 1; }
[[ -d "$ROOT/delta-ai-cli/delta_ai_cli" ]] || { echo "Delta AI CLI package is missing." >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Install Python 3 first: apt update && apt install -y python3 git" >&2; exit 1; }
if [[ -w /usr/local/bin ]]; then DEST=/usr/local/bin; else DEST="$HOME/.local/bin"; fi
install -d "$DEST"
printf -v ROOT_Q '%q' "$ROOT"
TMP="$DEST/.delta-ai.$$"
trap 'rm -f "$TMP"' EXIT
cat > "$TMP" <<EOF
#!/usr/bin/env bash
set -Eeuo pipefail
DELTA_AI_ROOT="${DELTA_AI_ROOT:-$ROOT_Q}"
export DELTA_AI_ROOT
exec bash "$DELTA_AI_ROOT/scripts/delta-ai" "\$@"
EOF
chmod 755 "$TMP"
mv -f "$TMP" "$DEST/delta-ai"
trap - EXIT
printf 'Installed: %s/delta-ai\n' "$DEST"
printf 'Project root: %s\nRun: delta-ai\n' "$ROOT"
if [[ "$DEST" == "$HOME/.local/bin" ]]; then
  case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add this to your shell profile: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;; esac
fi
