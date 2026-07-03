from enum import Enum


class DocumentType(str, Enum):
    invoice = "invoice"
    purchase_order = "purchase_order"
    delivery_note = "delivery_note"
    credit_note = "credit_note"
    unknown = "unknown"
