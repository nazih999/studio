from __future__ import annotations

import time
from typing import Any, Dict, Optional

import requests

from .config import StudioConfig
from .json_tools import ensure_dict, loads_jsonish


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, config: StudioConfig):
        self.config = config

    def generate(
        self,
        *,
        model: str,
        prompt: str,
        system: str,
        json_mode: bool = True,
        temperature: float = 0.25,
        retries: int = 2,
    ) -> str:
        payload: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "keep_alive": self.config.ollama_keep_alive,
            "options": {
                "temperature": temperature,
                "num_ctx": 32768,
            },
        }
        if json_mode:
            payload["format"] = "json"

        last_error: Optional[Exception] = None
        for attempt in range(retries + 1):
            try:
                response = requests.post(
                    self.config.ollama_api_url,
                    json=payload,
                    timeout=self.config.ollama_timeout_seconds,
                )
                response.raise_for_status()
                data = response.json()
                return str(data.get("response", "")).strip()
            except Exception as exc:  # requests raises several concrete exceptions.
                last_error = exc
                if attempt < retries:
                    time.sleep(5)
        raise OllamaError(f"Ollama call failed for {model}: {last_error}")

    def generate_json(self, *, role: str, prompt: str, system: str, temperature: float = 0.2) -> dict:
        model = self.config.role_models[role]
        raw = self.generate(
            model=model,
            prompt=prompt,
            system=system,
            json_mode=True,
            temperature=temperature,
        )
        try:
            return ensure_dict(loads_jsonish(raw))
        except ValueError:
            return {"raw": raw, "accepted": False, "problems": ["Model did not return valid JSON."]}
