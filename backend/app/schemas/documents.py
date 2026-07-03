from pydantic import BaseModel, Field

from app.schemas.common import DocumentType


class LineItem(BaseModel):
    material: str
    quantity: float = 0.0
    unit_price: float = 0.0
    tax: float = 0.0
    currency: str | None = None


class ExtractedDocument(BaseModel):
    document_id: str
    filename: str
    doc_type: DocumentType = DocumentType.unknown
    vendor: str | None = None
    gst_number: str | None = None
    invoice_number: str | None = None
    po_number: str | None = None
    currency: str | None = None
    payment_terms: str | None = None
    total_amount: float | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    text: str = ""
    line_items: list[LineItem] = Field(default_factory=list)


class UploadedDocument(BaseModel):
    document_id: str
    filename: str
    content_type: str
    size_bytes: int


class UploadResponse(BaseModel):
    documents: list[UploadedDocument]
