from __future__ import annotations

from app.schemas.documents import ExtractedDocument
from app.schemas.verification import Mismatch, VerificationResult


class InvoiceValidator:
    def validate(self, docs: list[ExtractedDocument], known_invoice_hashes: set[str]) -> VerificationResult:
        invoice = next((d for d in docs if d.doc_type.value == "invoice"), None)
        po = next((d for d in docs if d.doc_type.value == "purchase_order"), None)
        delivery = next((d for d in docs if d.doc_type.value == "delivery_note"), None)

        mismatches: list[Mismatch] = []

        if not invoice:
            mismatches.append(Mismatch(code="MISSING_INVOICE", message="No invoice document identified.", severity="high"))
        if invoice and po:
            if invoice.currency and po.currency and invoice.currency != po.currency:
                mismatches.append(Mismatch(code="CURRENCY_MISMATCH", message="Invoice currency differs from PO currency."))
            if invoice.gst_number and po.gst_number and invoice.gst_number != po.gst_number:
                mismatches.append(Mismatch(code="GST_MISMATCH", message="Invoice GST number differs from PO GST number."))

            po_by_material = {item.material.lower(): item for item in po.line_items}
            inv_by_material = {item.material.lower(): item for item in invoice.line_items}

            for material, po_item in po_by_material.items():
                inv_item = inv_by_material.get(material)
                if not inv_item:
                    mismatches.append(
                        Mismatch(code="MISSING_ITEM", message=f"Material '{po_item.material}' is in PO but missing in Invoice.")
                    )
                    continue
                if abs(inv_item.quantity - po_item.quantity) > 0.0001:
                    mismatches.append(
                        Mismatch(
                            code="QTY_MISMATCH",
                            message=(
                                f"Material '{po_item.material}' has qty mismatch: "
                                f"invoice={inv_item.quantity}, po={po_item.quantity}."
                            ),
                        )
                    )
                if abs(inv_item.unit_price - po_item.unit_price) > 0.0001:
                    mismatches.append(
                        Mismatch(
                            code="PRICE_MISMATCH",
                            message=(
                                f"Material '{po_item.material}' has unit price mismatch: "
                                f"invoice={inv_item.unit_price}, po={po_item.unit_price}."
                            ),
                        )
                    )

        if invoice and delivery:
            del_by_material = {item.material.lower(): item for item in delivery.line_items}
            inv_by_material = {item.material.lower(): item for item in invoice.line_items}
            for material, inv_item in inv_by_material.items():
                delivered = del_by_material.get(material)
                if delivered and inv_item.quantity > delivered.quantity:
                    mismatches.append(
                        Mismatch(
                            code="DELIVERY_QTY_MISMATCH",
                            message=(
                                f"Material '{inv_item.material}' invoiced qty {inv_item.quantity} "
                                f"is greater than delivered qty {delivered.quantity}."
                            ),
                        )
                    )

        duplicate_detected = False
        if invoice and invoice.invoice_number and invoice.invoice_number in known_invoice_hashes:
            duplicate_detected = True
            mismatches.append(
                Mismatch(code="DUPLICATE_INVOICE", message=f"Invoice number {invoice.invoice_number} appears duplicated.", severity="high")
            )

        mismatch_percentage = min(100.0, len(mismatches) * 12.5)
        confidence = max(0.3, 1.0 - (len(mismatches) * 0.1))
        is_valid = len([m for m in mismatches if m.severity == "high"]) == 0

        return VerificationResult(
            is_valid=is_valid,
            mismatch_percentage=mismatch_percentage,
            confidence=confidence,
            mismatches=mismatches,
            duplicate_detected=duplicate_detected,
        )


validator = InvoiceValidator()
