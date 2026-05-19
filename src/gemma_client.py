from __future__ import annotations

import os

import requests

from src.models import EvidenceChunk


class GemmaClientError(RuntimeError):
    pass


class GemmaClient:
    def __init__(
        self,
        backend: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        timeout_seconds: int | None = None,
    ) -> None:
        self.backend = backend or os.getenv("GEMMA_BACKEND", "mock")
        self.model = model or os.getenv("GEMMA_MODEL", "gemma4:e4b")
        self.base_url = (base_url or os.getenv("GEMMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.timeout_seconds = timeout_seconds or int(os.getenv("GEMMA_TIMEOUT_SECONDS", "120"))
        self.num_predict = int(os.getenv("GEMMA_NUM_PREDICT", "700"))
        self.num_ctx = int(os.getenv("GEMMA_NUM_CTX", "3072"))

    def generate_report(self, system_prompt: str, user_prompt: str, evidence: list[EvidenceChunk]) -> str:
        if self.backend == "mock":
            return ""
        if self.backend == "ollama":
            return self._generate_ollama(system_prompt, user_prompt)
        raise GemmaClientError(f"Unsupported GEMMA_BACKEND={self.backend!r}. Use 'mock' or 'ollama'.")

    def _generate_ollama(self, system_prompt: str, user_prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.2,
                "num_ctx": self.num_ctx,
                "num_predict": self.num_predict,
            },
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout_seconds,
            )
            if response.status_code >= 400:
                raise GemmaClientError(
                    f"Gemma backend returned HTTP {response.status_code}: {response.text.strip()[:800]}"
                )
        except requests.RequestException as exc:
            raise GemmaClientError(
                f"Gemma backend request failed. Check that Ollama is running at {self.base_url} "
                f"and model {self.model!r} is available."
            ) from exc
        data = response.json()
        return data.get("message", {}).get("content", "").strip()
