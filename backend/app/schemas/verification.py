from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.documents import ExtractedDocument


class Mismatch(BaseModel):
    code: str
    message: str
    severity: str = "medium"


class PolicyViolation(BaseModel):
    policy_id: str
    reason: str


class VerificationResult(BaseModel):
    is_valid: bool
    mismatch_percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    mismatches: list[Mismatch] = Field(default_factory=list)
    policy_violations: list[PolicyViolation] = Field(default_factory=list)
    duplicate_detected: bool = False


class CostSummary(BaseModel):
    llm_tokens_input: int = 0
    llm_tokens_output: int = 0
    estimated_cost_usd: float = 0.0


class VerificationRunResponse(BaseModel):
    run_id: str
    status: str
    processed_at: datetime
    processing_time_ms: int
    documents: list[ExtractedDocument]
    result: VerificationResult
    report_markdown: str
    cost_summary: CostSummary
    audit_events: list[str] = Field(default_factory=list)
