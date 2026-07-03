from __future__ import annotations

from typing import Any, TypedDict

from app.schemas.documents import ExtractedDocument
from app.schemas.verification import CostSummary, VerificationResult


class UploadedInput(TypedDict):
    document_id: str
    filename: str
    content_type: str
    content: bytes


class AgentState(TypedDict, total=False):
    run_id: str
    started_at: float
    processing_time_ms: int
    uploaded_docs: list[UploadedInput]
    extracted_docs: list[ExtractedDocument]
    verification_result: VerificationResult
    report_markdown: str
    audit_events: list[str]
    cost_summary: CostSummary
    known_invoice_numbers: set[str]
    metadata: dict[str, Any]
