from __future__ import annotations

from app.schemas.common import DocumentType
from app.services.llm_client import llm_client


class DocumentClassifier:
    def classify(self, text: str) -> tuple[DocumentType, float]:
        lower = text.lower()
        if "credit note" in lower:
            return DocumentType.credit_note, 0.91
        if "invoice" in lower:
            return DocumentType.invoice, 0.9
        if "purchase order" in lower or "po number" in lower:
            return DocumentType.purchase_order, 0.89
        if "delivery note" in lower or "delivered" in lower:
            return DocumentType.delivery_note, 0.87

        payload = llm_client.generate_json(
            "Classify the document as invoice, purchase_order, delivery_note, credit_note, unknown:\n" + text[:6000],
            fallback={"doc_type": "unknown", "confidence": 0.5},
        )
        doc_type_raw = str(payload.get("doc_type", "unknown"))
        confidence = float(payload.get("confidence", 0.5))
        try:
            return DocumentType(doc_type_raw), max(0.0, min(1.0, confidence))
        except Exception:
            return DocumentType.unknown, 0.5


classifier = DocumentClassifier()
