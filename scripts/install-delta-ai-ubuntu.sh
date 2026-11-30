#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="${DELTA_AI_ROOT:-/root/delta-ai}"
[[ -f "$ROOT/scripts/delta-ai" ]] || { echo "Delta AI launcher not found in $ROOT/scripts" >&2; exit 1; }
[[ "$(id -u)" -eq 0 ]] || { echo "Run this installer as root inside Ubuntu." >&2; exit 1; }
chmod 755 "$ROOT/scripts/delta-ai"
install -d /usr/local/bin
ln -sfn "$ROOT/scripts/delta-ai" /usr/local/bin/delta-ai
echo "Installed: /usr/local/bin/delta-ai"
echo "You can now type: delta-ai"
