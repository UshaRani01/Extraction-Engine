from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.agents.graph import run_verification
from app.core.config import settings
from app.schemas.verification import VerificationRunResponse
from app.services.rag import rag_service
from app.utils.hash_utils import sha256_bytes


router = APIRouter()

RUN_HISTORY: list[VerificationRunResponse] = []
KNOWN_INVOICE_NUMBERS: set[str] = set()
SEEN_FILE_HASHES: set[str] = set()


class PolicyUpsertRequest(BaseModel):
    policies: list[str]


@router.post("/verify", response_model=VerificationRunResponse)
async def verify_documents(
    invoice: UploadFile = File(...),
    purchase_order: UploadFile = File(...),
    delivery_note: UploadFile = File(...),
):
    files = [invoice, purchase_order, delivery_note]
    uploaded_docs = []

    for file in files:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail=f"Uploaded file {file.filename} is empty")

        file_hash = sha256_bytes(content)
        uploaded_docs.append(
            {
                "document_id": file_hash[:16],
                "filename": file.filename or "unknown",
                "content_type": file.content_type or "application/octet-stream",
                "content": content,
            }
        )
        SEEN_FILE_HASHES.add(file_hash)

    final_state = run_verification(uploaded_docs=uploaded_docs, known_invoice_numbers=KNOWN_INVOICE_NUMBERS)

    docs = final_state.get("extracted_docs", [])
    for doc in docs:
        if doc.invoice_number:
            KNOWN_INVOICE_NUMBERS.add(doc.invoice_number)

    response = VerificationRunResponse(
        run_id=final_state["run_id"],
        status="processed",
        processed_at=datetime.utcnow(),
        processing_time_ms=final_state.get("processing_time_ms", 0),
        documents=docs,
        result=final_state["verification_result"],
        report_markdown=final_state.get("report_markdown", ""),
        cost_summary=final_state.get("cost_summary"),
        audit_events=final_state.get("audit_events", []),
    )

    RUN_HISTORY.insert(0, response)
    del RUN_HISTORY[50:]
    return response


@router.get("/runs", response_model=list[VerificationRunResponse])
def list_runs():
    return RUN_HISTORY


@router.post("/policies")
def upsert_policies(payload: PolicyUpsertRequest):
    if not payload.policies:
        raise HTTPException(status_code=400, detail="No policies provided")

    count = rag_service.upsert_policies(payload.policies)
    return {"inserted": count, "collection": settings.qdrant_collection}
