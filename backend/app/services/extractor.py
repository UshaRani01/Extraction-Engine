from __future__ import annotations

import re

from app.schemas.documents import ExtractedDocument, LineItem
from app.services.llm_client import llm_client


class FieldExtractor:
    def _regex_find(self, pattern: str, text: str) -> str | None:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            return None
        return match.group(1).strip()

    def extract(self, document_id: str, filename: str, text: str, confidence: float) -> ExtractedDocument:
        vendor = self._regex_find(r"vendor[:\s]+([^\n]+)", text)
        gst = self._regex_find(r"gst[:\s]+([A-Z0-9-]+)", text)
        invoice_number = self._regex_find(r"invoice\s*(?:no|number)[:\s]+([A-Z0-9-]+)", text)
        po_number = self._regex_find(r"po\s*(?:no|number)[:\s]+([A-Z0-9-]+)", text)
        currency = self._regex_find(r"currency[:\s]+([A-Z]{3})", text)
        payment_terms = self._regex_find(r"payment terms[:\s]+([^\n]+)", text)

        prompt = (
            "Extract structured fields as JSON with keys: vendor, gst_number, invoice_number, po_number,"
            "currency, payment_terms, total_amount, line_items[{material, quantity, unit_price, tax, currency}]\n"
            f"Document text:\n{text[:12000]}"
        )
        ai = llm_client.generate_json(prompt, fallback={})

        line_items: list[LineItem] = []
        for row in ai.get("line_items", []):
            try:
                line_items.append(LineItem(**row))
            except Exception:
                continue

        return ExtractedDocument(
            document_id=document_id,
            filename=filename,
            vendor=ai.get("vendor") or vendor,
            gst_number=ai.get("gst_number") or gst,
            invoice_number=ai.get("invoice_number") or invoice_number,
            po_number=ai.get("po_number") or po_number,
            currency=ai.get("currency") or currency,
            payment_terms=ai.get("payment_terms") or payment_terms,
            total_amount=ai.get("total_amount"),
            confidence=confidence,
            text=text,
            line_items=line_items,
        )


extractor = FieldExtractor()
