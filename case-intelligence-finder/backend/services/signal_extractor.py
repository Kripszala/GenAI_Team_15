# backend/services/signal_extractor.py
# Stage 1: LLM-based extraction of structured diagnostic signals from raw ticket text.

import os
import re
import json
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

EXTRACTION_PROMPT = """You are a technical support signal extractor.
Given a customer support ticket description, extract structured diagnostic signals.

Return ONLY valid JSON matching this exact schema — no extra text, no markdown fences:
{{
  "symptoms": ["list", "of", "observed", "symptoms"],
  "component": "affected component name (Gateway | Auth | Reporting | Batch Worker | unknown)",
  "product_version": "version string or 'unknown'",
  "environment": "OS/infra details or 'unknown'",
  "recent_changes": ["list of recent changes mentioned"],
  "error_signatures": ["specific error messages, codes, or log strings"]
}}

Customer description:
{description}

Additional metadata: version={version}, component={component}
"""


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _fallback_signals(description: str, version: str, component: str) -> dict:
    """Keyword/regex extraction — no LLM needed, used when API is unavailable."""
    text = description.lower()

    # Component detection
    comp = component or "unknown"
    if not comp or comp == "unknown":
        for kw, name in [
            ("batch worker", "Batch Worker"), ("batch sync", "Batch Worker"),
            ("batch", "Batch Worker"), ("gateway", "Gateway"),
            ("auth", "Auth"), ("reporting", "Reporting"),
        ]:
            if kw in text:
                comp = name
                break

    # Version detection
    ver = version or "unknown"
    if not ver or ver == "unknown":
        m = re.search(r"v\d+\.\d+(\.\d+)?", description, re.IGNORECASE)
        if m:
            ver = m.group()

    # Symptoms — meaningful sentences
    sentences = [s.strip() for s in re.split(r"[.!?\n]", description) if len(s.strip()) > 15]
    symptoms = sentences[:4] if sentences else [description[:120]]

    # Error signatures
    error_sigs = []
    for pat in [r'"([^"]+)"', r"'([^']+)'", r"(\w+Error\b)", r"(\w+Exception\b)"]:
        for m in re.finditer(pat, description, re.IGNORECASE):
            val = next((g for g in m.groups() if g), None)
            if val:
                error_sigs.append(val)
    for kw in ["timeout warning", "timeout error", "stall at 80%", "80% completion",
               "connection refused", "out of memory", "null pointer"]:
        if kw in text and kw not in error_sigs:
            error_sigs.append(kw)

    # Recent changes
    recent = []
    for pat in [
        r"upgrad\w+\s+(?:to\s+)?[\w./v]+",
        r"migrat\w+\s+to\s+\S+",
        r"deploy\w+\s+\w+",
        r"install\w+\s+[\w.]+",
    ]:
        for m in re.finditer(pat, description, re.IGNORECASE):
            recent.append(m.group().strip())
    for pat in [r"last\s+(?:night|week|month)", r"\d+\s+days?\s+ago", r"yesterday"]:
        m = re.search(pat, text)
        if m:
            start = max(0, m.start() - 20)
            snippet = description[start: m.end() + 40].strip()
            recent.append(snippet)
            break

    return {
        "symptoms": symptoms,
        "component": comp,
        "product_version": ver,
        "environment": "unknown",
        "recent_changes": list(dict.fromkeys(recent))[:4],
        "error_signatures": list(dict.fromkeys(error_sigs))[:4],
    }


async def extract_signals(
    description: str,
    version: str = None,
    component: str = None,
) -> dict:
    """Call LLM to extract structured diagnostic signals; fall back to keyword extraction."""
    prompt = EXTRACTION_PROMPT.format(
        description=description,
        version=version or "unknown",
        component=component or "unknown",
    )

    try:
        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: _client.chat.completions.create(
                model=_MODEL,
                messages=[
                    {"role": "system", "content": "You are a precise JSON extractor. Output only valid JSON."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=512,
                temperature=0.1,
            ),
        )
        raw = _strip_code_fence(response.choices[0].message.content)
        signals = json.loads(raw)

        for key in ("symptoms", "component", "product_version", "environment",
                    "recent_changes", "error_signatures"):
            if key not in signals:
                signals[key] = [] if key in ("symptoms", "recent_changes", "error_signatures") else "unknown"

        if version:
            signals["product_version"] = version
        if component:
            signals["component"] = component

        return signals

    except Exception as exc:
        print(f"[signal_extractor] error: {exc} — using keyword fallback")
        return _fallback_signals(description, version or "unknown", component or "unknown")
