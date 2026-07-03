from __future__ import annotations

import base64

import google.generativeai as genai

from app.core.config import settings
from app.services.ocr.base import OCRResult


class GeminiOCRProvider:
    provider_name = "gemini_ocr"

    def extract_text(self, filename: str, content: bytes) -> OCRResult:
        del filename
        if not settings.gemini_api_key:
            text = content.decode("utf-8", errors="ignore")
            return OCRResult(text=text, confidence=0.57, provider=self.provider_name)

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel(settings.gemini_model)
        prompt = "Extract all text from this document. Return plain text only."
        payload = {
            "mime_type": "application/octet-stream",
            "data": base64.b64encode(content).decode("utf-8"),
        }
        response = model.generate_content([prompt, payload])
        text = response.text or ""
        return OCRResult(text=text, confidence=0.84, provider=self.provider_name)
