# backend/routers/triage.py

from fastapi import APIRouter, HTTPException
from models.schemas import TriageRequest, TriageResponse, PrecedentCard, ExtractedSignals
from services.signal_extractor import extract_signals
from services.retriever import multi_source_retrieve
from services.ranker import rank_results
from services.synthesizer import synthesize

router = APIRouter()


def _to_precedent_cards(items: list) -> list[PrecedentCard]:
    """Convert ranked dicts to PrecedentCard Pydantic models."""
    cards = []
    for item in items:
        try:
            cards.append(
                PrecedentCard(
                    id=item.get("id", ""),
                    source_type=item.get("source_type", ""),
                    title=item.get("title", ""),
                    relevance_score=round(float(item.get("relevance_score", 0)), 3),
                    confidence_label=item.get("confidence_label", "Low"),
                    why_matched=item.get("why_matched", ""),
                    version_match=bool(item.get("version_match", False)),
                    version_warning=item.get("version_warning"),
                    resolution_status=item.get("resolution_status", ""),
                    key_steps=item.get("key_steps", []),
                    source_link=item.get("source_link"),
                )
            )
        except Exception as exc:
            print(f"[triage router] card conversion error for {item.get('id')}: {exc}")
    return cards


@router.post("/triage", response_model=TriageResponse, summary="Triage a support ticket")
async def triage(request: TriageRequest):
    """
    Four-stage triage pipeline:
      1. Signal extraction  — LLM parses ticket into structured signals
      2. Multi-source retrieval — parallel semantic search across 4 knowledge sources
      3. Ranking & rationale — hybrid scoring + LLM "why matched" per card
      4. Grounded synthesis — 2–3 sentence triage summary
    """
    try:
        # Stage 1
        signals = await extract_signals(
            description=request.customer_description,
            version=request.product_version,
            component=request.component,
        )

        # Stage 2
        raw_results = await multi_source_retrieve(signals, top_k=10)

        # Stage 3
        ranked = await rank_results(raw_results, signals)

        # Stage 4
        summary = await synthesize(signals, ranked)

        # Build response
        extracted = ExtractedSignals(
            symptoms=signals.get("symptoms", []),
            component=signals.get("component", "unknown"),
            product_version=signals.get("product_version", "unknown"),
            environment=signals.get("environment", "unknown"),
            recent_changes=signals.get("recent_changes", []),
            error_signatures=signals.get("error_signatures", []),
        )

        return TriageResponse(
            ticket_id=request.ticket_id,
            extracted_signals=extracted,
            past_cases=_to_precedent_cards(ranked.get("past_cases", [])),
            active_cases=_to_precedent_cards(ranked.get("active_cases", [])),
            bugs=_to_precedent_cards(ranked.get("bugs", [])),
            playbooks=_to_precedent_cards(ranked.get("playbooks", [])),
            triage_summary=summary,
        )

    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Triage pipeline error: {str(exc)}")
