from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

import docx2txt
import pypdfium2 as pdfium
from flask import Flask, render_template_string, request
from pypdf import PdfReader
from werkzeug.utils import secure_filename

from ollama_proofreader import OllamaProofreader, OllamaUnavailableError
from ollama_runtime import OllamaRuntimeManager

APP_DIR = Path(__file__).resolve().parent
PORT = int(os.environ.get("PROOFREADER_PORT", "8766"))
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

SUPPORTED_MODELS = {"qwen2.5:7b-instruct", "qwen2.5:3b-instruct", "qwen2.5:1.5b-instruct"}
SUPPORTED_LANGUAGES = {"cs", "en"}
SUPPORTED_MODES = {"standard", "strict", "formal", "check_only"}
SUPPORTED_OCR_LANGUAGES = {"ces", "eng", "eng+ces"}


def resolve_node_bin() -> Path:
    candidates = [
        Path(value)
        for value in (
            os.environ.get("PROOFREADER_NODE_BIN"),
            shutil.which("node"),
            "/opt/homebrew/bin/node",
            "/usr/local/bin/node",
            "/Users/michalptacnik/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node",
        )
        if value
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Node.js was not found. Install Node.js 22+ to enable OCR.")


def ensure_text(value: object, *, context: str) -> str:
    if value is None:
        logger.warning("Missing text payload in %s; using empty string.", context)
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="ignore")
    if isinstance(value, str):
        return value
    logger.warning("Unexpected text payload type in %s: %s", context, type(value).__name__)
    return str(value)


def get_uploaded_filename(uploaded: object) -> str:
    name = getattr(uploaded, "filename", None)
    if name is None:
        return ""
    if isinstance(name, bytes):
        name = name.decode("utf-8", errors="ignore")
    if not isinstance(name, str):
        name = str(name)
    return name.strip()


def read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages).strip()


def render_pdf_pages(path: Path, work_dir: Path) -> list[Path]:
    pdf = pdfium.PdfDocument(str(path))
    image_paths: list[Path] = []
    for index in range(len(pdf)):
        page = pdf[index]
        bitmap = page.render(scale=2.0)
        pil_image = bitmap.to_pil()
        image_path = work_dir / f"page_{index + 1:04d}.png"
        pil_image.save(image_path)
        image_paths.append(image_path)
    return image_paths


def run_ocr(image_paths: list[Path], ocr_lang: str, work_dir: Path) -> str:
    node_bin = resolve_node_bin()
    out_json = work_dir / "ocr_output.json"
    subprocess.run(
        [
            str(node_bin),
            str(APP_DIR / "ocr_images.mjs"),
            ocr_lang,
            str(out_json),
            *[str(path) for path in image_paths],
        ],
        check=True,
        cwd=str(APP_DIR),
    )
    data = json.loads(out_json.read_text(encoding="utf-8"))
    return "\n\n".join(page["text"] for page in data["pages"]).strip()


def cleanup_extracted_text(text: str) -> str:
    cleaned = text.replace("\xa0", " ")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"(?<=\w)-\n(?=\w)", "", cleaned)
    cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned.strip()


def extract_document_text(path: Path, ocr_lang: str, work_dir: Path) -> tuple[str, str]:
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return ensure_text(read_txt(path), context=f"txt:{path.name}"), "plain text"

    if suffix == ".docx":
        text = ensure_text(docx2txt.process(str(path)), context=f"docx:{path.name}")
        return text.strip(), "docx text"

    if suffix == ".pdf":
        text = ensure_text(extract_pdf_text(path), context=f"pdf:{path.name}")
        compact = "".join(text.split())
        if len(compact) >= 40:
            return text, "pdf embedded text"
        image_paths = render_pdf_pages(path, work_dir)
        return ensure_text(run_ocr(image_paths, ocr_lang, work_dir), context=f"pdf-ocr:{path.name}"), f"pdf OCR ({ocr_lang})"

    if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}:
        return ensure_text(run_ocr([path], ocr_lang, work_dir), context=f"image-ocr:{path.name}"), f"image OCR ({ocr_lang})"

    raise ValueError(f"Unsupported file type: {suffix}")


SAMPLE_CS = """Dobrý den, posílám Vám návrh smlouvy. V příloze najdete poslední verzi, ale v odstavci 3 chybi čárka a formulace je trochu kostrbatá. Prosím dejte mi vědět jestli je text už v pořádku."""
SAMPLE_EN = """Hello, I am sending you the latest proposal draft. The structure is mostly fine but a few sentences are clumsy and there may be punctuation mistakes. Please review it and smooth it out if needed."""

app = Flask(__name__)

TEMPLATE = """
<!doctype html>
<html lang="cs">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Local Proofreader</title>
  <style>
    :root {
      --bg: #f4efe7;
      --panel: rgba(255,255,255,0.84);
      --ink: #1e293b;
      --muted: #667085;
      --line: #d7c9b8;
      --accent: #0f766e;
      --accent-2: #134e4a;
      --danger: #9f1239;
      --ok: #166534;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      color: var(--ink);
      font-family: "Iowan Old Style", "Palatino Linotype", Georgia, serif;
      background:
        radial-gradient(circle at top left, rgba(211, 186, 145, 0.32), transparent 24%),
        linear-gradient(145deg, #f7f2ea, #efe6da 62%, #ede3d6);
    }
    .shell {
      max-width: 1220px;
      margin: 0 auto;
      padding: 28px 20px 44px;
    }
    .hero {
      display: grid;
      gap: 10px;
      margin-bottom: 20px;
    }
    h1 {
      margin: 0;
      font-size: clamp(2.2rem, 4vw, 3.4rem);
      line-height: 0.96;
    }
    .lede {
      margin: 0;
      color: var(--muted);
      max-width: 840px;
      font-size: 1.08rem;
    }
    .layout {
      display: grid;
      gap: 18px;
    }
    @media (min-width: 980px) {
      .layout {
        grid-template-columns: 1.08fr 0.92fr;
      }
    }
    .panel {
      background: var(--panel);
      border: 1px solid rgba(215, 201, 184, 0.95);
      border-radius: 24px;
      padding: 18px;
      box-shadow: 0 22px 60px rgba(41, 37, 36, 0.08);
      backdrop-filter: blur(10px);
    }
    .panel h2 {
      margin: 0 0 10px;
      font-size: 1.35rem;
    }
    .sub {
      margin: 0 0 16px;
      color: var(--muted);
      font-size: 0.98rem;
    }
    .grid {
      display: grid;
      gap: 12px;
      grid-template-columns: 1fr;
      margin-bottom: 14px;
    }
    @media (min-width: 760px) {
      .grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
    }
    label {
      display: block;
      margin-bottom: 8px;
      font-weight: 700;
    }
    textarea, select, input[type="file"] {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: rgba(255,255,255,0.88);
      padding: 14px;
      font: inherit;
      color: var(--ink);
    }
    textarea {
      min-height: 300px;
      resize: vertical;
    }
    .actions {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 14px;
    }
    button {
      border: 0;
      border-radius: 999px;
      padding: 12px 18px;
      cursor: pointer;
      font: inherit;
      font-weight: 700;
    }
    .primary {
      background: var(--accent);
      color: white;
    }
    .secondary {
      background: #ede0cf;
      color: var(--accent-2);
    }
    .ghost {
      background: rgba(255,255,255,0.7);
      color: var(--ink);
      border: 1px solid var(--line);
    }
    .pillbar {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }
    .pill {
      display: inline-block;
      padding: 8px 11px;
      border-radius: 999px;
      font-size: 0.92rem;
      background: rgba(255,255,255,0.72);
      border: 1px solid var(--line);
    }
    .ok { color: var(--ok); }
    .warn { color: var(--danger); }
    .output {
      min-height: 320px;
    }
    .meta {
      display: grid;
      gap: 14px;
      margin-top: 16px;
    }
    .box {
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px;
      background: rgba(255,255,255,0.82);
      white-space: pre-wrap;
    }
    ul {
      margin: 0;
      padding-left: 18px;
    }
    .error {
      margin-top: 14px;
      color: var(--danger);
      font-weight: 700;
    }
  </style>
  <script>
    async function copyOutput() {
      const el = document.getElementById('output');
      if (!el) return;
      await navigator.clipboard.writeText(el.value || el.textContent || '');
    }
  </script>
</head>
<body>
  <div class="shell">
    <div class="hero">
      <h1>Local Proofreader</h1>
      <p class="lede">Lokální korektor přes Ollamu pro texty, PDF, DOCX a skeny. Výstup je vždy buď čisté <strong>VŠE OK</strong>, nebo rovnou opravený text připravený ke copy-paste.</p>
    </div>

    <div class="layout">
      <div class="panel">
        <h2>Vstup</h2>
        <p class="sub">Můžeš vložit text, nahrát jeden nebo více souborů, nebo oboje zkombinovat do jednoho průchodu.</p>
        <form method="post" enctype="multipart/form-data">
          <div class="grid">
            <div>
              <label for="language">Jazyk kontroly</label>
              <select name="language" id="language">
                <option value="cs" {% if language == 'cs' %}selected{% endif %}>Čeština</option>
                <option value="en" {% if language == 'en' %}selected{% endif %}>English</option>
              </select>
            </div>
            <div>
              <label for="mode">Režim</label>
              <select name="mode" id="mode">
                <option value="standard" {% if mode == 'standard' %}selected{% endif %}>Standard</option>
                <option value="strict" {% if mode == 'strict' %}selected{% endif %}>Strict</option>
                <option value="formal" {% if mode == 'formal' %}selected{% endif %}>Formal / business</option>
                <option value="check_only" {% if mode == 'check_only' %}selected{% endif %}>Jen zkontroluj</option>
              </select>
            </div>
            <div>
              <label for="llm_model">Ollama model</label>
              <select name="llm_model" id="llm_model">
                <option value="qwen2.5:7b-instruct" {% if llm_model == 'qwen2.5:7b-instruct' %}selected{% endif %}>qwen2.5:7b-instruct</option>
                <option value="qwen2.5:3b-instruct" {% if llm_model == 'qwen2.5:3b-instruct' %}selected{% endif %}>qwen2.5:3b-instruct</option>
                <option value="qwen2.5:1.5b-instruct" {% if llm_model == 'qwen2.5:1.5b-instruct' %}selected{% endif %}>qwen2.5:1.5b-instruct (rychlý)</option>
              </select>
              <p class="sub">Po prvním úspěšném výběru obě aplikace používají stejný lokální model. Tento výběr se použije jen tehdy, když žádný uložený model ještě není.</p>
            </div>
          </div>

          <div class="grid">
            <div>
              <label for="ocr_lang">OCR jazyk</label>
              <select name="ocr_lang" id="ocr_lang">
                <option value="ces" {% if ocr_lang == 'ces' %}selected{% endif %}>Czech OCR</option>
                <option value="eng" {% if ocr_lang == 'eng' %}selected{% endif %}>English OCR</option>
                <option value="eng+ces" {% if ocr_lang == 'eng+ces' %}selected{% endif %}>English + Czech OCR</option>
              </select>
            </div>
            <div style="grid-column: span 2;">
              <label for="documents">Dokumenty</label>
              <input id="documents" name="documents" type="file" multiple>
            </div>
          </div>

          <label for="text">Text ke kontrole</label>
          <textarea id="text" name="text" placeholder="Sem vlož svůj text nebo nech pole prázdné a nahraj jen soubory.">{{ text }}</textarea>

          <div class="actions">
            <button class="primary" type="submit" name="action" value="proofread">Zkontrolovat</button>
            <button class="secondary" type="submit" name="action" value="sample_cs">Ukázka CZ</button>
            <button class="secondary" type="submit" name="action" value="sample_en">Ukázka EN</button>
            <button class="ghost" type="submit" name="action" value="reset_model">Vybrat model znovu</button>
          </div>

          {% if error %}
          <div class="error">{{ error }}</div>
          {% endif %}
        </form>
      </div>

      <div class="panel">
        <h2>Výstup</h2>
        <p class="sub">Když je text v pořádku, dostaneš přímo verdict. Když není, dostaneš rovnou opravenou verzi.</p>

        <div class="pillbar">
          {% if verdict %}
          <span class="pill {% if verdict == 'VŠE OK' %}ok{% else %}warn{% endif %}">{{ verdict }}</span>
          {% endif %}
          {% if llm_status %}
          <span class="pill">{{ llm_status }}</span>
          {% endif %}
          {% if source_label %}
          <span class="pill">{{ source_label }}</span>
          {% endif %}
        </div>

        <textarea id="output" class="output" readonly>{{ output_text or "Zatím nic." }}</textarea>

        <div class="actions">
          <button class="ghost" type="button" onclick="copyOutput()">Kopírovat výstup</button>
        </div>

        <div class="meta">
          <div>
            <label>Souhrn</label>
            <div class="box">{{ summary or "Zatím nic." }}</div>
          </div>
          <div>
            <label>Na co si dát pozor</label>
            <div class="box">
              {% if issues %}
              <ul>
                {% for issue in issues %}
                <li>{{ issue }}</li>
                {% endfor %}
              </ul>
              {% else %}
              Bez poznámek.
              {% endif %}
            </div>
          </div>
          <div>
            <label>Extrahovaný vstup</label>
            <div class="box">{{ extracted_text or "Zatím nic." }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    text = ""
    extracted_text = ""
    output_text = ""
    summary = ""
    issues: list[str] = []
    error = ""
    verdict = ""
    source_label = ""
    llm_status = ""

    language = request.form.get("language", "cs")
    mode = request.form.get("mode", "standard")
    llm_model = request.form.get("llm_model", "qwen2.5:7b-instruct")
    ocr_lang = request.form.get("ocr_lang", "ces")
    language = language if language in SUPPORTED_LANGUAGES else "cs"
    mode = mode if mode in SUPPORTED_MODES else "standard"
    llm_model = llm_model if llm_model in SUPPORTED_MODELS else "qwen2.5:7b-instruct"
    ocr_lang = ocr_lang if ocr_lang in SUPPORTED_OCR_LANGUAGES else "ces"

    if request.method == "POST":
        action = request.form.get("action", "proofread")
        text = request.form.get("text", "").strip()

        if action == "reset_model":
            OllamaRuntimeManager().forget_selected_model()
            summary = "Uložený model byl zapomenut. Při další kontrole aplikace znovu použije vhodný lokální model, nebo stáhne výchozí."
        elif action == "sample_cs":
            text = SAMPLE_CS
        elif action == "sample_en":
            text = SAMPLE_EN
        else:
            uploads = [item for item in request.files.getlist("documents") if get_uploaded_filename(item)]
            source_parts: list[str] = []
            extracted_parts: list[str] = []

            if uploads:
                with tempfile.TemporaryDirectory(prefix="proofreader-") as tmp_dir_name:
                    tmp_dir = Path(tmp_dir_name)
                    for uploaded in uploads:
                        original_name = get_uploaded_filename(uploaded)
                        suffix = Path(original_name).suffix.lower()
                        safe_name = secure_filename(Path(original_name).stem) or uuid.uuid4().hex
                        file_work_dir = tmp_dir / safe_name
                        file_work_dir.mkdir(parents=True, exist_ok=True)
                        stored_path = tmp_dir / f"{safe_name}{suffix}"
                        uploaded.save(stored_path)
                        raw_text, source = extract_document_text(stored_path, ocr_lang=ocr_lang, work_dir=file_work_dir)
                        cleaned_text = cleanup_extracted_text(raw_text)
                        if cleaned_text:
                            extracted_parts.append(f"===== {original_name} =====\n{cleaned_text}")
                        source_parts.append(f"{original_name}: {source}")

            if extracted_parts:
                extracted_text = "\n\n".join(extracted_parts)
                text = f"{text}\n\n{extracted_text}".strip() if text else extracted_text
            source_label = " | ".join(source_parts)

            if not text.strip():
                error = "Vlož text nebo nahraj aspoň jeden soubor."
            else:
                proofreader = OllamaProofreader(model=llm_model)
                try:
                    result = proofreader.proofread(text, language=language, mode=mode)
                except (OllamaUnavailableError, FileNotFoundError, subprocess.CalledProcessError, ValueError) as exc:
                    error = f"Zpracování selhalo: {exc}"
                else:
                    verdict = "VŠE OK" if result.verdict == "ok" else "NAVRŽENÁ OPRAVA"
                    output_text = "VŠE OK" if result.verdict == "ok" else result.corrected_text
                    summary = result.summary
                    issues = result.issues
                    llm_status = f"Ollama · {result.model}"
                    if not extracted_text:
                        extracted_text = text

    return render_template_string(
        TEMPLATE,
        text=text,
        extracted_text=extracted_text,
        output_text=output_text,
        summary=summary,
        issues=issues,
        error=error,
        verdict=verdict,
        source_label=source_label,
        llm_status=llm_status,
        language=language,
        mode=mode,
        llm_model=llm_model,
        ocr_lang=ocr_lang,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=PORT, debug=False)
