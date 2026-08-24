#!/bin/zsh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
chmod +x \
  "$ROOT_DIR/run_gui.sh" \
  "$ROOT_DIR/scripts/bootstrap_mac.sh" \
  "$ROOT_DIR/scripts/launch_mac_app.sh" \
  "$ROOT_DIR/scripts/build_macos_app.sh" \
  "$ROOT_DIR/scripts/smoke_test.sh" \
  "$ROOT_DIR/Proofreader.app/Contents/MacOS/Proofreader"

echo "$ROOT_DIR/Proofreader.app"
