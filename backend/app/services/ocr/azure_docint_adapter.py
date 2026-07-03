from __future__ import annotations

from app.core.config import settings
from app.services.ocr.base import OCRResult


class AzureDocIntProvider:
    provider_name = "azure_document_intelligence"

    def extract_text(self, filename: str, content: bytes) -> OCRResult:
        del filename
        if not settings.azure_doc_int_endpoint or not settings.azure_doc_int_key:
            text = content.decode("utf-8", errors="ignore")
            return OCRResult(text=text, confidence=0.58, provider=self.provider_name)

        from azure.ai.formrecognizer import DocumentAnalysisClient
        from azure.core.credentials import AzureKeyCredential

        client = DocumentAnalysisClient(
            endpoint=settings.azure_doc_int_endpoint,
            credential=AzureKeyCredential(settings.azure_doc_int_key),
        )
        poller = client.begin_analyze_document("prebuilt-document", content)
        result = poller.result()

        lines: list[str] = []
        for page in result.pages:
            for line in page.lines:
                lines.append(line.content)

        text = "\n".join(lines)
        return OCRResult(text=text, confidence=0.88, provider=self.provider_name)
