from __future__ import annotations

from app.services.ocr.base import OCRResult


class PaddleOCRProvider:
    provider_name = "paddleocr"

    def extract_text(self, filename: str, content: bytes) -> OCRResult:
        # Placeholder fallback. For production, convert PDF/pages to images and pass to PaddleOCR().
        del filename
        text = content.decode("utf-8", errors="ignore")
        confidence = 0.72 if text else 0.45
        return OCRResult(text=text, confidence=confidence, provider=self.provider_name)
