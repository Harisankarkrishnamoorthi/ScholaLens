"""
Provider-independent LLM service.

Configured purely via environment variables (no hardcoded API keys):
- LLM_PROVIDER: "none" (default — extractive grounded mode) | "openai" | "gemini" | "ollama"
- LLM_MODEL: model name (e.g., "gpt-4o-mini", "gemini-2.0-flash", "llama3.2")
- LLM_API_KEY: provider API key (kept only in backend/.env)
- LLM_BASE_URL: optional base URL (e.g., for OpenAI-compatible servers or Ollama)

When no LLM provider/key is configured, callers should fall back cleanly to
honest extractive synthesis built directly from retrieved chunks rather than
returning fake or invented AI responses.
"""
from __future__ import annotations

import logging
import os

import httpx

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.provider = (provider or os.getenv("LLM_PROVIDER", "none")).strip().lower()
        self.model = (model or os.getenv("LLM_MODEL", "")).strip()
        self.api_key = (api_key if api_key is not None else os.getenv("LLM_API_KEY", "")).strip()
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "")).strip().rstrip("/")
        self.timeout_seconds = timeout_seconds

    @property
    def is_configured(self) -> bool:
        if self.provider in ("none", ""):
            return False
        if self.provider == "ollama":
            return bool(self.model)
        if self.provider in ("openai", "gemini"):
            return bool(self.api_key and self.model)
        return False

    def generate(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str | None:
        """Return generated text, or None if no external LLM is configured or reachable."""
        if not self.is_configured:
            return None

        try:
            if self.provider == "openai":
                return self._call_openai_compatible(system_prompt, user_prompt, temperature)
            if self.provider == "gemini":
                return self._call_gemini(system_prompt, user_prompt, temperature)
            if self.provider == "ollama":
                return self._call_ollama(system_prompt, user_prompt, temperature)
        except Exception as exc:
            logger.warning("LLM provider '%s' call failed: %s", self.provider, exc)
            return None
        return None

    def _call_openai_compatible(
        self, system_prompt: str, user_prompt: str, temperature: float
    ) -> str:
        url = f"{self.base_url or 'https://api.openai.com/v1'}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        with httpx.Client(timeout=self.timeout_seconds) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return str(data["choices"][0]["message"]["content"]).strip()

    def _call_gemini(
        self, system_prompt: str, user_prompt: str, temperature: float
    ) -> str:
        base = self.base_url or "https://generativelanguage.googleapis.com/v1beta"
        url = f"{base}/models/{self.model}:generateContent"
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        with httpx.Client(timeout=self.timeout_seconds) as client:
            resp = client.post(url, params={"key": self.api_key}, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return str(data["candidates"][0]["content"]["parts"][0]["text"]).strip()

    def _call_ollama(
        self, system_prompt: str, user_prompt: str, temperature: float
    ) -> str:
        url = f"{self.base_url or 'http://localhost:11434'}/api/chat"
        payload = {
            "model": self.model,
            "stream": False,
            "options": {"temperature": temperature},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        with httpx.Client(timeout=self.timeout_seconds) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return str(data["message"]["content"]).strip()
