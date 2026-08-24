#!/bin/zsh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

STAMP_DIR="$ROOT_DIR/.bootstrap"
REQ_STAMP="$STAMP_DIR/requirements.sha"
NPM_STAMP="$STAMP_DIR/npm.sha"
VENV_DIR="$ROOT_DIR/.venv"
DEFAULT_MODEL="${PROOFREADER_DEFAULT_MODEL:-qwen2.5:7b-instruct}"
OLLAMA_DMG_URL="${PROOFREADER_OLLAMA_DMG_URL:-https://ollama.com/download/Ollama.dmg}"
PYTHON_DOWNLOAD_URL="${PROOFREADER_PYTHON_DOWNLOAD_URL:-https://www.python.org/downloads/macos/}"
PYTHON_BIN=""
NODE_BIN=""
NPM_BIN=""

mkdir -p "$STAMP_DIR"

log() {
  echo "[bootstrap] $*"
}

show_error() {
  local message="$1"
  if [[ "${PROOFREADER_NO_DIALOGS:-0}" == "1" ]]; then
    echo "$message" >&2
    return
  fi
  osascript -e "display alert \"Local Proofreader\" message \"$message\" as critical"
}

show_info() {
  local message="$1"
  if [[ "${PROOFREADER_NO_DIALOGS:-0}" == "1" ]]; then
    echo "$message"
    return
  fi
  osascript -e "display dialog \"$message\" buttons {\"OK\"} default button \"OK\""
}

hash_file() {
  shasum -a 256 "$1" | awk '{print $1}'
}

ensure_python() {
  local candidates=(
    python3.12
    python3.11
    python3.10
    /Users/michalptacnik/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12
    /Users/michalptacnik/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
    python3
  )
  for candidate in "${candidates[@]}"; do
    if ! command -v "$candidate" >/dev/null 2>&1 && [[ ! -x "$candidate" ]]; then
      continue
    fi
    local resolved="$candidate"
    if command -v "$candidate" >/dev/null 2>&1; then
      resolved="$(command -v "$candidate")"
    fi
    if "$resolved" - <<'PY' >/dev/null 2>&1
import sys
raise SystemExit(0 if sys.version_info >= (3, 10) else 1)
PY
    then
      PYTHON_BIN="$resolved"
      return
    fi
  done

  show_info "Local Proofreader potřebuje Python 3.10 nebo novější. Otevírám oficiální stránku pro stažení."
  open "$PYTHON_DOWNLOAD_URL" >/dev/null 2>&1 || true
  show_error "Python 3.10+ nebyl nalezen. Nainstaluj ho a spusť aplikaci znovu."
  exit 1
}

venv_python_compatible() {
  if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    return 1
  fi
  "$VENV_DIR/bin/python" - <<'PY' >/dev/null 2>&1
import sys
raise SystemExit(0 if sys.version_info >= (3, 10) else 1)
PY
}

reset_venv_if_incompatible() {
  if [[ -d "$VENV_DIR" ]] && ! venv_python_compatible; then
    log "removing incompatible virtual environment"
    rm -rf "$VENV_DIR"
  fi
}

ensure_node() {
  local candidates=(
    "${PROOFREADER_NODE_BIN:-}"
    "$(command -v node 2>/dev/null || true)"
    /opt/homebrew/bin/node
    /usr/local/bin/node
    /Users/michalptacnik/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node
  )
  for candidate in "${candidates[@]}"; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      NODE_BIN="$candidate"
      export PROOFREADER_NODE_BIN="$NODE_BIN"
      local npm_candidate="${candidate:h}/npm"
      if [[ -x "$npm_candidate" ]]; then
        NPM_BIN="$npm_candidate"
      elif command -v npm >/dev/null 2>&1; then
        NPM_BIN="$(command -v npm)"
      fi
      return 0
    fi
  done

  show_info "OCR pro skenované PDF a obrázky potřebuje Node.js 22+. Otevírám oficiální stránku pro stažení."
  open "https://nodejs.org/en/download" >/dev/null 2>&1 || true
  return 1
}

ensure_venv() {
  ensure_python
  reset_venv_if_incompatible
  if [[ ! -x "$VENV_DIR/bin/python" ]]; then
    log "creating virtual environment"
    "$PYTHON_BIN" -m venv "$VENV_DIR"
  fi
}

install_python_requirements() {
  local current_hash
  current_hash="$(hash_file "$ROOT_DIR/requirements.txt")"
  if [[ -f "$REQ_STAMP" ]] && [[ "$(cat "$REQ_STAMP")" == "$current_hash" ]]; then
    return
  fi

  log "installing python requirements"
  "$VENV_DIR/bin/python" -m pip install --upgrade pip setuptools wheel
  "$VENV_DIR/bin/pip" install -r "$ROOT_DIR/requirements.txt"
  printf '%s' "$current_hash" > "$REQ_STAMP"
}

install_node_requirements() {
  if ! ensure_node; then
    return
  fi
  if [[ -z "$NPM_BIN" ]]; then
    show_error "Node.js byl nalezen, ale chybí npm. Nainstaluj prosím plnou verzi Node.js 22+ a spusť aplikaci znovu."
    exit 1
  fi
  local current_hash
  if [[ -f "$ROOT_DIR/package-lock.json" ]]; then
    current_hash="$(hash_file "$ROOT_DIR/package-lock.json")"
  else
    current_hash="$(hash_file "$ROOT_DIR/package.json")"
  fi
  if [[ -f "$NPM_STAMP" ]] && [[ "$(cat "$NPM_STAMP")" == "$current_hash" ]]; then
    return
  fi

  log "installing node requirements"
  "$NPM_BIN" install --no-fund --no-audit
  printf '%s' "$current_hash" > "$NPM_STAMP"
}

ensure_ollama_downloaded() {
  if [[ -x "/Applications/Ollama.app/Contents/Resources/ollama" ]] || command -v ollama >/dev/null 2>&1; then
    return
  fi

  local dmg_path="$HOME/Downloads/Ollama.dmg"
  log "downloading Ollama dmg"
  curl --fail --location --retry 3 --output "$dmg_path" "$OLLAMA_DMG_URL"
  open "$dmg_path" >/dev/null 2>&1 || true
  show_error "Ollama byla stažena do ~/Downloads/Ollama.dmg. Dokonči instalaci přetažením do Applications a pak spusť Local Proofreader znovu."
  exit 1
}

warm_default_model() {
  if [[ "${PROOFREADER_SKIP_MODEL_PULL:-0}" == "1" ]]; then
    return
  fi
  local ollama_bin=""
  if [[ -x "/Applications/Ollama.app/Contents/Resources/ollama" ]]; then
    ollama_bin="/Applications/Ollama.app/Contents/Resources/ollama"
  elif command -v ollama >/dev/null 2>&1; then
    ollama_bin="$(command -v ollama)"
  else
    return
  fi
  if "$ollama_bin" list 2>/dev/null | awk 'NR > 1 && NF { found = 1 } END { exit(found ? 0 : 1) }'; then
    return
  fi

  log "warming default ollama model in background: $DEFAULT_MODEL"
  ("$ollama_bin" pull "$DEFAULT_MODEL" >/dev/null 2>&1 || true) &
}

main() {
  ensure_venv
  install_python_requirements
  install_node_requirements
  ensure_ollama_downloaded
  warm_default_model
}

main "$@"
