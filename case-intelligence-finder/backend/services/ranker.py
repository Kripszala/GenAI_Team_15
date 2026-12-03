# backend/services/ranker.py
# Stage 3: Hybrid relevance ranking + LLM rationale generation.

import os
import json
import re
import asyncio
import httpx
from openai import OpenAI
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

_client = OpenAI(
    api_key=os.getenv("TCS_API_KEY", ""),
    base_url=os.getenv("TCS_BASE_URL", "https://genailab.tcs.in/v1"),
    http_client=httpx.Client(verify=False),
)
_MODEL = os.getenv("LLM_MODEL", "azure/genailab-maas-gpt-4.1")

RATIONALE_PROMPT = """You are a support triage expert.
Given an incoming ticket's extracted signals and a matched knowledge item, generate:
1. A "why_matched" explanation (1-2 sentences, specific to the overlap)
2. Any version mismatch warnings (null if versions match or are both unknown)
3. 3-5 concrete next-step actions extracted verbatim from the resolution field

Signals: {signals}
Matched item: {item}

Return ONLY valid JSON (no markdown, no extra text):
{{"why_matched": "...", "version_warning": "..." or null, "key_steps": ["step1", "step2", ...]}}
"""


# ── Scoring ──────────────────────────────────────────────────────────────────

def _version_match(item: dict, signals: dict) -> bool:
    iv = str(item.get("product_version", "")).lower().strip()
    sv = str(signals.get("product_version", "")).lower().strip()
    return iv == sv and iv not in ("", "unknown")


def compute_score(item: dict, signals: dict) -> float:
    semantic = float(item.get("semantic_score", 0.0))
    quality = float(item.get("confidence_weight", 0.5))
    version_bonus = 0.15 if _version_match(item, signals) else 0.0
    return round(min(semantic * 0.60 + quality * 0.25 + version_bonus + 0.05, 1.0), 3)


def _confidence_label(score: float) -> str:
    if score >= 0.75:
        return "High"
    if score >= 0.50:
        return "Medium"
    return "Low"


# ── LLM Rationale ────────────────────────────────────────────────────────────

def _strip_fence(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _split_resolution(resolution: str) -> list:
    """Split a resolution blob into individual ordered steps."""
    if not resolution:
        return []
    # Split on "Step N:" or "N." at start of line or after newline
    parts = re.split(r"\n?\s*(?:Step\s+\d+[:.]\s*|\d+[.)]\s+)", resolution, flags=re.IGNORECASE)
    steps = [p.strip() for p in parts if p.strip() and len(p.strip()) > 8]
    if len(steps) > 1:
        return steps[:7]
    # Fall back to newline split
    lines = [l.strip() for l in resolution.split("\n") if l.strip() and len(l.strip()) > 8]
    return lines[:7] if lines else [resolution[:180]]


def _generate_rationale_sync(signals: dict, item: dict) -> dict:
    prompt = RATIONALE_PROMPT.format(
        signals=json.dumps(signals, default=str),
        item=json.dumps({k: v for k, v in item.items() if k != "semantic_score"}, default=str),
    )
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": "You are a precise JSON generator. Output only valid JSON."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=400,
            temperature=0.2,
        )
        return json.loads(_strip_fence(resp.choices[0].message.content))
    except Exception as exc:
        print(f"[ranker] rationale error: {exc}")
        resolution = item.get("resolution", "")
        return {
            "why_matched": f"Matched on {item.get('component','component')} {item.get('product_version','')} symptoms.",
            "version_warning": None,
            "key_steps": _split_resolution(resolution),
        }


async def _generate_rationale(signals: dict, item: dict) -> dict:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _generate_rationale_sync, signals, item)


# ── Main ranking function ─────────────────────────────────────────────────────

async def rank_results(raw: Dict[str, List[Dict]], signals: dict) -> Dict[str, List[Dict]]:
    ranked: Dict[str, List[Dict]] = {}

    for category, items in raw.items():
        scored = [(item, compute_score(item, signals)) for item in items]
        scored.sort(key=lambda x: x[1], reverse=True)
        top_items = scored[:10]

        rationale_tasks = [_generate_rationale(signals, item) for item, _ in top_items]
        rationales = await asyncio.gather(*rationale_tasks)

        cards = []
        for (item, score), rationale in zip(top_items, rationales):
            match = _version_match(item, signals)
            version_warn = rationale.get("version_warning")
            if not match and not version_warn:
                iv = item.get("product_version", "unknown")
                sv = signals.get("product_version", "unknown")
                if iv not in ("", "unknown") and sv not in ("", "unknown"):
                    version_warn = f"Item is for {iv}; customer is on {sv}. Verify applicability."

            cards.append({
                **item,
                "relevance_score": score,
                "confidence_label": _confidence_label(score),
                "why_matched": rationale.get("why_matched", "Matched by symptom similarity."),
                "version_warning": version_warn,
                "version_match": match,
                "key_steps": rationale.get("key_steps", []),
            })

        ranked[category] = sorted(cards, key=lambda x: x["relevance_score"], reverse=True)[:5]

    return ranked
