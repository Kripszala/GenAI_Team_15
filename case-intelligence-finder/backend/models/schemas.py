# backend/models/schemas.py

from pydantic import BaseModel, Field
from typing import List, Optional


# ─── Request Models ──────────────────────────────────────────────────────────

class TriageRequest(BaseModel):
    ticket_id: str = Field(..., example="CASE-9104")
    customer_description: str = Field(
        ...,
        example="Since upgrading to v4.2, batch syncs stall at 80% with timeout warnings."
    )
    product_version: Optional[str] = Field(None, example="v4.2")
    component: Optional[str] = Field(None, example="Gateway")
    severity: Optional[str] = Field(None, example="2")


class FeedbackRequest(BaseModel):
    ticket_id: str = Field(..., example="CASE-9104")
    item_id: str = Field(..., example="BUG-3312")
    feedback_type: str = Field(
        ...,
        description="One of: confirmed_fix | not_helpful | flag_gap | link_duplicate",
        example="confirmed_fix"
    )
    notes: Optional[str] = Field(None, example="Applied BATCH_WORKER_POOL=20, issue resolved.")


# ─── Response Models ─────────────────────────────────────────────────────────

class ExtractedSignals(BaseModel):
    symptoms: List[str]
    component: str
    product_version: str
    environment: str
    recent_changes: List[str]
    error_signatures: List[str]


class PrecedentCard(BaseModel):
    id: str
    source_type: str            # past_case | active_case | bug | playbook
    title: str
    relevance_score: float      # 0.0–1.0
    confidence_label: str       # High | Medium | Low
    why_matched: str            # LLM-generated rationale
    version_match: bool
    version_warning: Optional[str]
    resolution_status: str
    key_steps: List[str]        # Extracted action steps
    source_link: Optional[str]


class TriageResponse(BaseModel):
    ticket_id: str
    extracted_signals: ExtractedSignals
    past_cases: List[PrecedentCard]
    active_cases: List[PrecedentCard]
    bugs: List[PrecedentCard]
    playbooks: List[PrecedentCard]
    triage_summary: str         # 2–3 sentence LLM synthesis


class FeedbackResponse(BaseModel):
    status: str
    message: str
