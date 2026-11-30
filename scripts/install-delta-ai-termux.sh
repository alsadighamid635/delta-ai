#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
ROOT="${DELTA_AI_ROOT:-$HOME/delta-ai}"
[[ -d "$ROOT/.git" ]] || { echo "Repository not found at $ROOT. Set DELTA_AI_ROOT to its location." >&2; exit 1; }
command -v python >/dev/null 2>&1 || { echo "Python is required. Install it with: pkg install python" >&2; exit 1; }
install -d "$PREFIX/bin"
printf -v ROOT_Q '%q' "$ROOT"
TMP="$PREFIX/bin/.delta-ai.$$"
trap 'rm -f "$TMP"' EXIT
cat > "$TMP" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
DELTA_AI_ROOT="\${DELTA_AI_ROOT:-$ROOT_Q}"
export DELTA_AI_ROOT
exec bash "\$DELTA_AI_ROOT/scripts/delta-ai" "\$@"
EOF
chmod 755 "$TMP"
mv -f "$TMP" "$PREFIX/bin/delta-ai"
trap - EXIT
case ":$PATH:" in *":$PREFIX/bin:"*) ;; *) echo "Add $PREFIX/bin to PATH if the delta-ai command is not found." ;; esac
printf 'Installed native Termux launcher: %s/bin/delta-ai\n' "$PREFIX"
printf 'Project root: %s\nRun: delta-ai\n' "$ROOT"
