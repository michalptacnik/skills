from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any
from urllib import error, request

from ollama_runtime import OllamaRuntimeError, OllamaRuntimeManager, OllamaSession


@dataclass
class ProofreadResult:
    verdict: str
    corrected_text: str
    issues: list[str]
    summary: str
    model: str
    available: bool


class OllamaUnavailableError(RuntimeError):
    pass


class OllamaProofreader:
    MAX_CHARS_PER_CHUNK = 2200

    def __init__(self, base_url: str = "http://127.0.0.1:11434", model: str = "qwen2.5:7b-instruct") -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.runtime = OllamaRuntimeManager()

    def proofread(self, text: str, *, language: str = "cs", mode: str = "standard") -> ProofreadResult:
        session: OllamaSession | None = None
        try:
            session = self.runtime.ensure_model(self.model)
            self.model = session.model
            return self._proofread_document(text, language=language, mode=mode)
        except OllamaRuntimeError as exc:
            raise OllamaUnavailableError(str(exc)) from exc
        finally:
            if session is not None:
                self.runtime.cleanup(session)

    def _proofread_document(self, text: str, *, language: str, mode: str) -> ProofreadResult:
        chunks = self._chunk_text(text)
        if not chunks:
            return ProofreadResult("ok", text, [], "Prázdný vstup.", self.model, True)

        corrected_chunks: list[str] = []
        issues: list[str] = []
        all_ok = True

        for chunk in chunks:
            result = self._proofread_chunk(chunk, language=language, mode=mode)
            corrected_chunks.append(result.corrected_text)
            issues.extend(result.issues)
            if result.verdict != "ok":
                all_ok = False

        corrected_text = "\n\n".join(part.strip() for part in corrected_chunks if part.strip()).strip()
        if self._normalize_text(corrected_text) == self._normalize_text(text):
            corrected_text = text.strip()
            all_ok = True

        summary = "Text je v pořádku." if all_ok else "Našel jsem chyby nebo místa k uhlazení."
        return ProofreadResult(
            verdict="ok" if all_ok else "revised",
            corrected_text=corrected_text,
            issues=self._dedupe(issues)[:12],
            summary=summary,
            model=self.model,
            available=True,
        )

    def _proofread_chunk(self, text: str, *, language: str, mode: str) -> ProofreadResult:
        parsed = self._run_json_task(
            system_prompt=self._system_prompt(language=language, mode=mode),
            user_prompt=self._user_prompt(text),
            schema=self._schema(),
            fallback_text=text,
            num_predict=max(600, min(len(text) * 2, 4000)),
        )
        corrected_text = str(parsed.get("corrected_text", "")).strip() or text
        issues = parsed.get("issues", [])
        if not isinstance(issues, list):
            issues = []
        verdict = str(parsed.get("status", "revised")).strip().lower()
        if self._normalize_text(corrected_text) == self._normalize_text(text):
            verdict = "ok"
            corrected_text = text
        else:
            verdict = "revised"
        summary = str(parsed.get("summary", "")).strip()
        return ProofreadResult(
            verdict=verdict,
            corrected_text=corrected_text,
            issues=[str(item) for item in issues if str(item).strip()],
            summary=summary,
            model=self.model,
            available=True,
        )

    def _run_json_task(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: dict[str, Any],
        fallback_text: str,
        num_predict: int,
    ) -> dict[str, Any]:
        payload = {
            "model": self.model,
            "stream": False,
            # "json" is supported by more Ollama versions than JSON Schema. We validate
            # the response ourselves, so older local installations remain usable.
            "format": "json",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0.1,
                "num_predict": num_predict,
            },
        }
        response = self._post_json("/api/chat", payload)
        message = response.get("message", {}) if isinstance(response, dict) else {}
        content = message.get("content", "")
        parsed = self._parse_json_content(content)
        if parsed is None:
            return {
                "status": "revised",
                "corrected_text": fallback_text,
                "issues": ["Model vrátil neplatný JSON."],
                "summary": "Výstup modelu nešel bezpečně použít.",
            }
        return parsed

    def _parse_json_content(self, content: object) -> dict[str, Any] | None:
        if not isinstance(content, str):
            return None
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start < 0 or end < start:
            return None
        try:
            parsed = json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None

    def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        endpoint = f"{self.base_url}{path}"
        body = json.dumps(payload).encode("utf-8")
        req = request.Request(
            endpoint,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=300) as resp:
                data = resp.read().decode("utf-8", errors="ignore")
        except error.URLError as exc:
            raise OllamaUnavailableError(f"Ollama is not reachable at {self.base_url}") from exc
        try:
            return json.loads(data)
        except json.JSONDecodeError as exc:
            raise OllamaUnavailableError(f"Ollama returned invalid JSON from {path}") from exc

    def _system_prompt(self, *, language: str, mode: str) -> str:
        style_instruction = {
            "standard": "Oprav pravopis, interpunkci, překlepy, gramatiku a zjevné OCR artefakty. Styl upravuj jen lehce.",
            "strict": "Buď přísnější: oprav pravopis, gramatiku, interpunkci, opakování, neobratné formulace i zjevné OCR chyby.",
            "formal": "Udělej z textu profesionální a čistý výstup. Zachovej význam, ale uhlazuj formulace a tón.",
            "check_only": "Text oprav jen minimálně. Pokud je v pořádku, vrať ho beze změny.",
        }.get(mode, "Oprav pravopis, interpunkci, gramatiku a zjevné OCR artefakty.")

        if language == "en":
            return (
                "You are a local proofreading assistant for business and general documents. "
                "Return JSON only. Preserve meaning, structure, headings, numbers, and facts. "
                "Do not invent information. "
                f"{style_instruction} "
                "If the text is already fine, set status to ok and keep corrected_text effectively unchanged."
            )

        return (
            "Jsi lokální korektor českých a smíšených dokumentů. "
            "Vracej pouze JSON podle schématu. "
            "Zachovej význam, fakta, čísla, strukturu, odstavce a názvy. "
            "Nevymýšlej nový obsah. "
            f"{style_instruction} "
            "Pokud je text už v pořádku, nastav status na ok a corrected_text nech prakticky beze změny."
        )

    def _user_prompt(self, text: str) -> str:
        return "Zkontroluj tento text a vrať JSON.\n\nTEXT:\n" + text

    def _schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "status": {"type": "string"},
                "corrected_text": {"type": "string"},
                "issues": {"type": "array", "items": {"type": "string"}},
                "summary": {"type": "string"},
            },
            "required": ["status", "corrected_text", "issues", "summary"],
        }

    def _chunk_text(self, text: str) -> list[str]:
        normalized = text.strip()
        if not normalized:
            return []
        if len(normalized) <= self.MAX_CHARS_PER_CHUNK:
            return [normalized]
        paragraphs = re.split(r"\n{2,}", normalized)
        chunks: list[str] = []
        current = ""
        for paragraph in paragraphs:
            piece = paragraph.strip()
            if not piece:
                continue
            candidate = f"{current}\n\n{piece}".strip() if current else piece
            if len(candidate) <= self.MAX_CHARS_PER_CHUNK:
                current = candidate
                continue
            if current:
                chunks.append(current)
            if len(piece) <= self.MAX_CHARS_PER_CHUNK:
                current = piece
                continue
            start = 0
            while start < len(piece):
                end = start + self.MAX_CHARS_PER_CHUNK
                chunks.append(piece[start:end].strip())
                start = end
            current = ""
        if current:
            chunks.append(current)
        return [chunk for chunk in chunks if chunk]

    def _normalize_text(self, text: str) -> str:
        return re.sub(r"\s+", " ", text or "").strip()

    def _dedupe(self, items: list[str]) -> list[str]:
        seen: set[str] = set()
        out: list[str] = []
        for item in items:
            normalized = item.strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            out.append(normalized)
        return out
