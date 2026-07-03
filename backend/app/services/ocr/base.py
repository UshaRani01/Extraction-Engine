from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from app.core.config import settings


@dataclass
class OCRResult:
    text: str
    confidence: float
    provider: str


class OCRProvider(Protocol):
    def extract_text(self, filename: str, content: bytes) -> OCRResult: ...


class DecodingOCRProvider:
    provider_name = "decoder"

    def extract_text(self, filename: str, content: bytes) -> OCRResult:
        del filename
        text = content.decode("utf-8", errors="ignore")
        return OCRResult(text=text, confidence=0.55, provider=self.provider_name)


def get_ocr_provider():
    strategy = settings.ocr_strategy.lower()
    if strategy == "paddle":
        from app.services.ocr.paddle_adapter import PaddleOCRProvider

        return PaddleOCRProvider()
    if strategy == "azure":
        from app.services.ocr.azure_docint_adapter import AzureDocIntProvider

        return AzureDocIntProvider()
    if strategy == "gemini":
        from app.services.ocr.gemini_ocr_adapter import GeminiOCRProvider

        return GeminiOCRProvider()

    from app.services.ocr.hybrid_adapter import HybridOCRProvider

    return HybridOCRProvider()
