# backend/services/synthesizer.py
# Stage 4: Grounded synthesis — produces the 2–3 sentence triage summary for the TSR.

import os
import json
import asyncio
import httpx
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_client = OpenAI(
    api_key=os.getenv("TCS_API_KEY", ""),
    base_url=os.getenv("TCS_BASE_URL", "https://genailab.tcs.in/v1"),
    http_client=httpx.Client(verify=False),
)
_MODEL = os.getenv("LLM_MODEL", "azure/genailab-maas-gpt-4.1")

SYNTHESIS_PROMPT = """You are a support triage summarizer.
Based on the extracted signals and the top matches found, write a 2–3 sentence triage summary for the TSR that:
- Identifies the most likely root cause (cite item IDs when referencing matches)
- Calls out any active concurrent incidents if present
- Recommends the FIRST specific action to take

RULES:
- Do NOT invent information not present in the matches.
- If no strong match (all Low confidence), say so and suggest escalation.
- Keep it concise — a TSR should be able to act on this in under 10 seconds.

Signals:
{signals}

Top matches (up to 4, one per source):
{top_matches}
"""

_NO_MATCH_SUMMARY = (
    "No strong historical precedent found for this ticket. "
    "The described symptoms are novel or use different terminology than the knowledge base. "
    "Recommend escalating to Tier-2 support and filing a new knowledge-base entry after resolution."
)


def _pick_top_matches(ranked: dict) -> list:
    top = []
    for items in ranked.values():
        if items:
            best = items[0]
            top.append({
                "id": best.get("id"),
                "source_type": best.get("source_type"),
                "title": best.get("title"),
                "confidence_label": best.get("confidence_label"),
                "why_matched": best.get("why_matched"),
                "key_steps": best.get("key_steps", [])[:3],
            })
    return top[:4]


def _synthesize_sync(signals: dict, top_matches: list) -> str:
    if not top_matches or all(m.get("confidence_label") == "Low" for m in top_matches):
        return _NO_MATCH_SUMMARY

    prompt = SYNTHESIS_PROMPT.format(
        signals=json.dumps(signals, default=str),
        top_matches=json.dumps(top_matches, default=str),
    )
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": "You are a concise technical support triage assistant."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=256,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()
    except Exception as exc:
        print(f"[synthesizer] error: {exc}")
        best = top_matches[0]
        steps = best.get("key_steps", [])
        return (
            f"Best match: {best['id']} – {best['title']} ({best['confidence_label']} confidence). "
            f"Suggested first step: {steps[0] if steps else 'Review resolution steps in source.'}"
        )


async def synthesize(signals: dict, ranked: dict) -> str:
    top_matches = _pick_top_matches(ranked)
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _synthesize_sync, signals, top_matches)
