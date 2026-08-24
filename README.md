# Local Proofreader

Lokální macOS korektor textů a dokumentů přes Ollamu.

Spuštění jedním klikem:

- `Proofreader.app`

## Co umí

- kontrola vloženého textu
- kontrola `txt`, `docx`, `pdf` a obrázků
- OCR pro skenované PDF a obrázky
- lokální korektura přes Ollamu
- výstup:
  - `VŠE OK`
  - nebo opravený text připravený ke copy-paste

## První spuštění

Bootstrap automaticky:

- vytvoří `.venv`
- doinstaluje Python závislosti
- doinstaluje Node závislosti pro OCR
- pokud chybí Ollama, stáhne `Ollama.dmg`
- najde už existující použitelný lokální model; výchozí `qwen2.5:7b-instruct` stáhne jen pokud žádný není
- uloží výběr společně s Anonymiserem do `~/Library/Application Support/LocalOllamaTools/model.json`

## Mac spuštění

1. Otevři složku projektu.
2. Dvojklik na `Proofreader.app`.
3. Aplikace spustí lokální web na `http://127.0.0.1:8766`.

Alternativa:

- `./run_gui.sh`

## Smoke test

```bash
PROOFREADER_NO_DIALOGS=1 PROOFREADER_SKIP_BROWSER=1 ./scripts/smoke_test.sh
```
