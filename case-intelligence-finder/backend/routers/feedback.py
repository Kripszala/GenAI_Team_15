# backend/routers/feedback.py

import json
from pathlib import Path
from fastapi import APIRouter
from models.schemas import FeedbackRequest, FeedbackResponse
from datetime import datetime

router = APIRouter()

FEEDBACK_LOG = Path("./feedback_log.jsonl")
VALID_FEEDBACK_TYPES = {"confirmed_fix", "not_helpful", "flag_gap", "link_duplicate"}


@router.post("/feedback", response_model=FeedbackResponse, summary="Submit TSR feedback on a precedent card")
async def submit_feedback(request: FeedbackRequest):
    """
    Records TSR feedback (helpful / not helpful / flag gap / link duplicate) for a precedent card.
    Feedback is appended to a JSONL log file for offline model improvement.
    """
    feedback_type = request.feedback_type.lower()
    if feedback_type not in VALID_FEEDBACK_TYPES:
        return FeedbackResponse(
            status="error",
            message=f"Invalid feedback_type '{feedback_type}'. "
                    f"Must be one of: {', '.join(sorted(VALID_FEEDBACK_TYPES))}",
        )

    record = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "ticket_id": request.ticket_id,
        "item_id": request.item_id,
        "feedback_type": feedback_type,
        "notes": request.notes or "",
    }

    try:
        with open(FEEDBACK_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except IOError as exc:
        return FeedbackResponse(
            status="error",
            message=f"Failed to persist feedback: {exc}",
        )

    return FeedbackResponse(
        status="success",
        message=f"Feedback '{feedback_type}' recorded for item {request.item_id} on ticket {request.ticket_id}.",
    )
