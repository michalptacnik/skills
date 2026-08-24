#!/bin/zsh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
URL="${PROOFREADER_URL:-http://127.0.0.1:8766}"

export PROOFREADER_NO_DIALOGS=1
export PROOFREADER_SKIP_BROWSER=1

"$ROOT_DIR/scripts/launch_mac_app.sh" --restart
curl -fsS "$URL" >/dev/null
echo "Smoke test OK"
