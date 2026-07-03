from __future__ import annotations

import json
from typing import Any

from app.core.config import settings


class LLMClient:
    def __init__(self) -> None:
        self.provider = "openai" if settings.openai_api_key else "gemini" if settings.gemini_api_key else "mock"

    def generate_text(self, prompt: str) -> str:
        if self.provider == "mock":
            return "Mock response: no LLM provider configured."

        if self.provider == "openai":
            from openai import OpenAI

            client = OpenAI(api_key=settings.openai_api_key)
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
            return response.choices[0].message.content or ""

        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel(settings.gemini_model)
        response = model.generate_content(prompt)
        return response.text or ""

    def generate_json(self, prompt: str, fallback: dict[str, Any]) -> dict[str, Any]:
        text = self.generate_text(prompt + "\nRespond ONLY with JSON.")
        try:
            cleaned = text.strip().removeprefix("```json").removesuffix("```").strip()
            return json.loads(cleaned)
        except Exception:
            return fallback


llm_client = LLMClient()
