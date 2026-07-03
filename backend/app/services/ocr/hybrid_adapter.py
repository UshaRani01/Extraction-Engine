from __future__ import annotations

from app.services.ocr.azure_docint_adapter import AzureDocIntProvider
from app.services.ocr.base import OCRResult
from app.services.ocr.gemini_ocr_adapter import GeminiOCRProvider
from app.services.ocr.paddle_adapter import PaddleOCRProvider


class HybridOCRProvider:
    provider_name = "hybrid"

    def __init__(self) -> None:
        self.providers = [AzureDocIntProvider(), GeminiOCRProvider(), PaddleOCRProvider()]

    def extract_text(self, filename: str, content: bytes) -> OCRResult:
        best = OCRResult(text="", confidence=0.0, provider=self.provider_name)
        for provider in self.providers:
            try:
                result = provider.extract_text(filename, content)
                if result.confidence > best.confidence and result.text.strip():
                    best = result
            except Exception:
                continue

        if not best.text:
            best = OCRResult(text=content.decode("utf-8", errors="ignore"), confidence=0.4, provider=self.provider_name)
        return best
