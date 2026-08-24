from __future__ import annotations

import json
import os
import socket
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


class OllamaRuntimeError(RuntimeError):
    pass


@dataclass
class OllamaSession:
    started_here: bool
    model_ready: bool
    model: str


class OllamaRuntimeManager:
    """Share one verified local Ollama model between the Mac utilities."""

    PREFERRED_MODELS = (
        "qwen2.5:7b-instruct",
        "qwen2.5:3b-instruct",
        "qwen2.5:1.5b-instruct",
    )
    MIN_BILLION_PARAMETERS = float(os.environ.get("LOCAL_OLLAMA_MIN_BILLION_PARAMETERS", "3"))

    def __init__(self, host: str = "127.0.0.1", port: int = 11434, startup_timeout: float = 15.0) -> None:
        self.host = host
        self.port = port
        self.startup_timeout = startup_timeout
        self.process: subprocess.Popen[str] | None = None
        self.binary = self._find_binary()

    @property
    def registry_path(self) -> Path:
        custom_path = os.environ.get("LOCAL_OLLAMA_TOOLS_REGISTRY")
        if custom_path:
            return Path(custom_path).expanduser()
        return Path.home() / "Library" / "Application Support" / "LocalOllamaTools" / "model.json"

    def ensure_model(self, preferred_model: str | None = None) -> OllamaSession:
        started_here = False
        if not self.is_running():
            self.start()
            started_here = True
        return OllamaSession(started_here, True, self.resolve_model(preferred_model))

    def resolve_model(self, preferred_model: str | None = None) -> str:
        saved_model = self._saved_model()
        installed = self.installed_models()
        if saved_model and saved_model in installed and self.model_size_billions(saved_model) >= self.MIN_BILLION_PARAMETERS:
            return saved_model
        existing = self._first_usable_model(installed)
        if existing:
            self._save_model(existing)
            return existing
        model = preferred_model or self.PREFERRED_MODELS[0]
        self.pull_model(model)
        self._save_model(model)
        return model

    def forget_selected_model(self) -> None:
        try:
            self.registry_path.unlink()
        except FileNotFoundError:
            pass

    def cleanup(self, session: OllamaSession) -> None:
        if session.started_here:
            self.stop()

    def is_running(self) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            return sock.connect_ex((self.host, self.port)) == 0

    def start(self) -> None:
        if self.is_running():
            return
        if self.binary is None:
            raise OllamaRuntimeError("Ollama binary was not found. Install Ollama first.")
        self.process = subprocess.Popen([str(self.binary), "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
        deadline = time.time() + self.startup_timeout
        while time.time() < deadline:
            if self.is_running():
                return
            time.sleep(0.25)
        raise OllamaRuntimeError("Ollama server did not start in time.")

    def stop(self) -> None:
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
        self.process = None

    def pull_model(self, model: str) -> None:
        if self.binary is None:
            raise OllamaRuntimeError("Ollama binary was not found. Install Ollama first.")
        if model in self.installed_models():
            return
        try:
            subprocess.run([str(self.binary), "pull", model], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
        except subprocess.CalledProcessError as exc:
            raise OllamaRuntimeError(f"Failed to pull Ollama model '{model}'.") from exc

    def installed_models(self) -> list[str]:
        if self.binary is None:
            return []
        try:
            result = subprocess.run([str(self.binary), "list"], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        except subprocess.CalledProcessError:
            return []
        return [line.split()[0] for line in result.stdout.splitlines()[1:] if line.split()]

    def _first_usable_model(self, installed: list[str]) -> str | None:
        for model in self.PREFERRED_MODELS:
            if model in installed and self.model_size_billions(model) >= self.MIN_BILLION_PARAMETERS:
                return model
        return next((model for model in installed if self.model_size_billions(model) >= self.MIN_BILLION_PARAMETERS), None)

    def model_size_billions(self, model: str) -> float:
        """Read parameter size from Ollama metadata, regardless of model family."""
        if self.binary is None:
            return 0.0
        try:
            result = subprocess.run(
                [str(self.binary), "show", model],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
            )
        except subprocess.CalledProcessError:
            return 0.0
        import re

        match = re.search(r"(\d+(?:\.\d+)?)\s*B\b", result.stdout, flags=re.IGNORECASE)
        return float(match.group(1)) if match else 0.0

    def _saved_model(self) -> str | None:
        try:
            payload = json.loads(self.registry_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, OSError, json.JSONDecodeError):
            return None
        model = payload.get("model") if isinstance(payload, dict) else None
        return model if isinstance(model, str) and model.strip() else None

    def _save_model(self, model: str) -> None:
        try:
            self.registry_path.parent.mkdir(parents=True, exist_ok=True)
            self.registry_path.write_text(json.dumps({"model": model}) + "\n", encoding="utf-8")
        except OSError as exc:
            raise OllamaRuntimeError("Could not save the selected local Ollama model.") from exc

    def _find_binary(self) -> Path | None:
        for candidate in (
            Path("/usr/local/bin/ollama"),
            Path("/opt/homebrew/bin/ollama"),
            Path("/Applications/Ollama.app/Contents/Resources/ollama"),
        ):
            if candidate.exists():
                return candidate
        return None
