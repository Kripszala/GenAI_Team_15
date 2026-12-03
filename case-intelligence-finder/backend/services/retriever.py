# backend/services/retriever.py
# Stage 2: Multi-source parallel retrieval from the vector store.

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db.vector_store import VectorStore

# Singleton vector store (shared across requests)
_vs = VectorStore()

SOURCE_TYPES = ["past_case", "active_case", "bug", "playbook"]


async def search_source(
    query: str,
    source_type: str,
    filters: dict,
    top_k: int,
) -> list:
    """
    Run a single semantic search against one knowledge source type.
    Runs in a thread pool so the async await is non-blocking.
    """
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None,
        lambda: _vs.search(
            query=query,
            source_type=source_type,
            filters=filters,
            top_k=top_k,
        ),
    )


async def multi_source_retrieve(signals: dict, top_k: int = 10) -> dict:
    """
    Fan-out semantic search across all 4 knowledge sources in parallel.

    Args:
        signals: Structured signals dict from signal_extractor.
        top_k:   Maximum results to retrieve per source.

    Returns:
        {
            "past_cases": [...],
            "active_cases": [...],
            "bugs": [...],
            "playbooks": [...],
        }
    """
    # Build the semantic query string from extracted signals
    symptom_tokens = signals.get("symptoms", [])
    error_tokens = signals.get("error_signatures", [])
    component = signals.get("component", "")
    version = signals.get("product_version", "")

    query_parts = symptom_tokens + error_tokens + [component, version]
    query = " ".join(t for t in query_parts if t and t.lower() != "unknown")

    if not query.strip():
        query = signals.get("customer_description", "support issue")

    # Optional: soft-filter by version for structured boost (not strict)
    version_filter: dict = {}  # ChromaDB where-filter — keep empty to broaden recall

    # Run all 4 source searches concurrently
    past, active, bugs, playbooks = await asyncio.gather(
        search_source(query, "past_case",   version_filter, top_k),
        search_source(query, "active_case", version_filter, top_k),
        search_source(query, "bug",         version_filter, top_k),
        search_source(query, "playbook",    version_filter, top_k),
    )

    return {
        "past_cases":   past,
        "active_cases": active,
        "bugs":         bugs,
        "playbooks":    playbooks,
    }
