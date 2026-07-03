from __future__ import annotations

from datetime import datetime

from app.schemas.documents import ExtractedDocument
from app.schemas.verification import VerificationResult


class ReportingService:
    def build_markdown_report(self, docs: list[ExtractedDocument], result: VerificationResult, processing_ms: int) -> str:
        lines = [
            "# AP Verification Report",
            "",
            f"Generated At: {datetime.utcnow().isoformat()}Z",
            f"Processing Time (ms): {processing_ms}",
            f"Valid: {'YES' if result.is_valid else 'NO'}",
            f"AI Confidence: {result.confidence:.2f}",
            f"Mismatch Percentage: {result.mismatch_percentage:.1f}%",
            "",
            "## Documents",
        ]

        for doc in docs:
            lines.extend(
                [
                    f"- {doc.filename}",
                    f"  - Type: {doc.doc_type.value}",
                    f"  - Vendor: {doc.vendor or 'N/A'}",
                    f"  - Invoice Number: {doc.invoice_number or 'N/A'}",
                    f"  - PO Number: {doc.po_number or 'N/A'}",
                    f"  - Currency: {doc.currency or 'N/A'}",
                ]
            )

        lines.append("")
        lines.append("## Mismatches")
        if result.mismatches:
            for mismatch in result.mismatches:
                lines.append(f"- [{mismatch.severity.upper()}] {mismatch.code}: {mismatch.message}")
        else:
            lines.append("- No mismatches detected.")

        lines.append("")
        lines.append("## Policy Violations")
        if result.policy_violations:
            for violation in result.policy_violations:
                lines.append(f"- {violation.policy_id}: {violation.reason}")
        else:
            lines.append("- No policy violations detected.")

        return "\n".join(lines)


reporting_service = ReportingService()
