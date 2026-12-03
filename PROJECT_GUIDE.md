# Case Intelligence & Precedent Finder: AI-Assisted Support Triage & Resolution

## Complete Project Guide

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture Overview](#2-architecture-overview)
3. [Tech Stack](#3-tech-stack)
4. [Folder Structure](#4-folder-structure)
5. [Data Layer – Knowledge Sources](#5-data-layer--knowledge-sources)
6. [Backend – Triage Orchestration Service](#6-backend--triage-orchestration-service)
7. [AI/ML Layer – Signal Extraction & Retrieval](#7-aiml-layer--signal-extraction--retrieval)
8. [Frontend – TSR Triage Interface](#8-frontend--tsr-triage-interface)
9. [Step-by-Step Implementation](#9-step-by-step-implementation)
10. [API Reference](#10-api-reference)
11. [Evaluation & Test Scenarios](#11-evaluation--test-scenarios)
12. [Deployment](#12-deployment)
13. [Architecture Diagram (Mermaid)](#13-architecture-diagram-mermaid)

---

## 1. Project Overview

**Goal:** Build an intelligent triage assistant for Technical Support Representatives (TSRs) that:

- Parses incoming customer problem statements (plain English)
- Extracts technical signals (component, version, symptom, environment)
- Searches across 4 knowledge sources simultaneously:
  1. Historical resolved cases
  2. Active / open peer cases
  3. Known engineering bugs
  4. Troubleshooting playbooks
- Returns ranked, explainable precedent cards with actionable next steps

**Target Users:** TSRs, Escalation Engineers, Support Operations Leads

---

## 2. Architecture Overview

The system is organized into **4 modular layers**:

```
┌─────────────────────────────────────────────────────┐
│          Layer 1: TSR Triage Interface (Web UI)      │
│   New case intake + categorized results workspace    │
└───────────────────────┬─────────────────────────────┘
                        │ REST / WebSocket
┌───────────────────────▼─────────────────────────────┐
│    Layer 2: Triage Orchestration Service (API)       │
│  Signal extraction → parallel retrieval → ranking   │
└───────┬──────────────────────────────────┬──────────┘
        │                                  │
┌───────▼───────┐                 ┌────────▼─────────┐
│  Layer 3:     │                 │  Layer 4:        │
│  Unified      │                 │  Synthesis &     │
│  Knowledge &  │                 │  Grounding       │
│  Context Layer│                 │  Engine (LLM)    │
│  (Vector DB + │                 │  (Gemini / GPT)  │
│   Metadata DB)│                 │                  │
└───────────────┘                 └──────────────────┘
```

### Data Flow

```
Customer Ticket (plain text)
        ↓
  Signal Extraction (LLM + NER)
        ↓
  Parallel Multi-Source Search
  ┌─────┬─────────┬────────┬──────────┐
  │Past │ Active  │  Bugs  │Playbooks │
  │Cases│ Cases   │        │          │
  └─────┴─────────┴────────┴──────────┘
        ↓
  Relevance Ranking (semantic + metadata)
        ↓
  Grounded Synthesis (LLM)
        ↓
  Precedent Cards → TSR UI
```

---

## 3. Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + TypeScript + Tailwind CSS |
| Backend API | Python FastAPI |
| LLM / AI | Google Gemini 1.5 Pro (via Vertex AI) or OpenAI GPT-4o |
| Embeddings | `text-embedding-004` (Google) or `text-embedding-3-small` (OpenAI) |
| Vector Store | ChromaDB (local) or Vertex AI Vector Search (cloud) |
| Metadata Store | SQLite (dev) / PostgreSQL (prod) |
| Orchestration | LangChain or LlamaIndex |
| Deployment | Google Cloud Run + Cloud Storage |

---

## 4. Folder Structure

```
case-intelligence-finder/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── routers/
│   │   ├── triage.py              # /api/triage endpoint
│   │   └── feedback.py            # /api/feedback endpoint
│   ├── services/
│   │   ├── signal_extractor.py    # Stage 1: LLM-based signal extraction
│   │   ├── retriever.py           # Stage 2: Multi-source vector search
│   │   ├── ranker.py              # Hybrid relevance ranking
│   │   └── synthesizer.py        # Stage 3: LLM grounded synthesis
│   ├── db/
│   │   ├── vector_store.py        # ChromaDB / Vertex AI Vector Search
│   │   ├── metadata_store.py      # SQLite/PostgreSQL metadata queries
│   │   └── ingestion.py           # Data ingestion pipeline
│   ├── models/
│   │   ├── schemas.py             # Pydantic request/response models
│   │   └── knowledge_item.py      # Unified knowledge item dataclass
│   ├── data/
│   │   ├── sample_cases.json      # Historical resolved cases (seed data)
│   │   ├── active_cases.json      # Active/open cases (seed data)
│   │   ├── bugs.json              # Engineering bug records (seed data)
│   │   └── playbooks.json         # Troubleshooting playbooks (seed data)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── TicketInput.tsx    # New case intake panel
│   │   │   ├── SignalPanel.tsx    # Extracted signals display
│   │   │   ├── PrecedentCard.tsx  # Individual result card
│   │   │   ├── ResultsWorkspace.tsx # Categorized results grid
│   │   │   └── FeedbackButtons.tsx
│   │   ├── api/
│   │   │   └── triageApi.ts       # API calls to backend
│   │   └── types/
│   │       └── index.ts
│   ├── package.json
│   └── tailwind.config.js
├── architecture_diagram.png
├── edge_case_matrix.md
└── README.md
```

---

## 5. Data Layer – Knowledge Sources

### 5.1 Data Schema

Each knowledge source follows a **Unified Knowledge Item** schema:

```python
# backend/models/knowledge_item.py

from dataclasses import dataclass
from typing import Optional, List
from enum import Enum

class SourceType(str, Enum):
    PAST_CASE = "past_case"
    ACTIVE_CASE = "active_case"
    BUG = "bug"
    PLAYBOOK = "playbook"

class ResolutionStatus(str, Enum):
    CONFIRMED = "confirmed"
    UNVERIFIED = "unverified"
    IN_PROGRESS = "in_progress"
    OPEN = "open"

@dataclass
class KnowledgeItem:
    id: str                          # e.g., CASE-9088, BUG-3312, PB-109
    source_type: SourceType
    title: str
    description: str                 # Full text for embedding
    component: str                   # e.g., "Gateway", "Batch Worker"
    product_version: str             # e.g., "v4.2"
    environment: Optional[str]       # e.g., "Linux, Kubernetes"
    symptoms: List[str]              # Extracted symptom tags
    resolution: Optional[str]        # Verified fix or workaround
    resolution_status: ResolutionStatus
    created_at: str
    closed_at: Optional[str]
    assigned_tsr: Optional[str]
    tags: List[str]
    confidence_weight: float         # Pre-computed quality weight (0.0–1.0)
```

### 5.2 Sample Seed Data

**`data/bugs.json`** (excerpt):
```json
[
  {
    "id": "BUG-3312",
    "source_type": "bug",
    "title": "Connection pool exhaustion in v4.2 async batch worker under high latency",
    "description": "Thread-pool starvation in CSV serializer causes batch sync jobs to stall at approximately 80% completion when network latency exceeds 200ms. Manifests as timeout warnings despite normal CPU and memory metrics.",
    "component": "Gateway / Batch Worker",
    "product_version": "v4.2",
    "environment": "All environments",
    "symptoms": ["batch stall at 80%", "timeout warning", "normal cpu memory"],
    "resolution": "Increase async worker pool size: set BATCH_WORKER_POOL=20 in gateway.conf. Restart gateway service. Verify with: grep 'pool_size' /var/log/gateway.log",
    "resolution_status": "in_progress",
    "created_at": "2026-11-28",
    "closed_at": null,
    "assigned_tsr": null,
    "tags": ["v4.2", "batch", "gateway", "timeout", "pool-exhaustion"],
    "confidence_weight": 0.9
  }
]
```

**`data/playbooks.json`** (excerpt):
```json
[
  {
    "id": "PB-109",
    "source_type": "playbook",
    "title": "Mitigating v4.2 Batch Worker Pool Exhaustion",
    "description": "Official runbook for diagnosing and mitigating connection pool exhaustion in Gateway v4.2 batch workers. Covers log verification, configuration tuning, and rollback procedure.",
    "component": "Gateway",
    "product_version": "v4.2",
    "environment": "Linux, Windows Server",
    "symptoms": ["batch sync stall", "80% hang", "timeout", "pool exhaustion"],
    "resolution": "Step 1: Check logs: grep 'pool_exhausted' /var/log/gateway.log\nStep 2: Set BATCH_WORKER_POOL=20 in gateway.conf\nStep 3: Restart: systemctl restart gateway\nStep 4: Monitor: watch -n5 'gateway-cli pool-status'",
    "resolution_status": "confirmed",
    "created_at": "2026-11-29",
    "closed_at": null,
    "assigned_tsr": null,
    "tags": ["v4.2", "playbook", "batch", "gateway", "official"],
    "confidence_weight": 1.0
  }
]
```

### 5.3 Data Ingestion Pipeline

```python
# backend/db/ingestion.py

import json
from pathlib import Path
from vector_store import VectorStore
from metadata_store import MetadataStore

def ingest_all():
    vs = VectorStore()
    ms = MetadataStore()
    data_dir = Path("data")

    for file in ["sample_cases.json", "active_cases.json", "bugs.json", "playbooks.json"]:
        with open(data_dir / file) as f:
            items = json.load(f)
        for item in items:
            # Store full text embedding
            text = f"{item['title']}. {item['description']}. Symptoms: {', '.join(item['symptoms'])}"
            vs.add(id=item["id"], text=text, metadata=item)
            # Store structured metadata for filtering
            ms.insert(item)

    print(f"Ingestion complete.")
```

---

## 6. Backend – Triage Orchestration Service

### 6.1 FastAPI Entry Point

```python
# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import triage, feedback

app = FastAPI(title="Case Intelligence & Precedent Finder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(triage.router, prefix="/api")
app.include_router(feedback.router, prefix="/api")
```

### 6.2 Request/Response Schemas

```python
# backend/models/schemas.py

from pydantic import BaseModel
from typing import List, Optional

class TriageRequest(BaseModel):
    ticket_id: str
    customer_description: str
    product_version: Optional[str] = None
    component: Optional[str] = None
    severity: Optional[str] = None

class ExtractedSignals(BaseModel):
    symptoms: List[str]
    component: str
    product_version: str
    environment: str
    recent_changes: List[str]
    error_signatures: List[str]

class PrecedentCard(BaseModel):
    id: str
    source_type: str           # past_case | active_case | bug | playbook
    title: str
    relevance_score: float     # 0.0–1.0
    confidence_label: str      # High | Medium | Low
    why_matched: str           # LLM-generated rationale
    version_match: bool
    version_warning: Optional[str]
    resolution_status: str
    key_steps: List[str]       # Extracted action steps
    source_link: Optional[str]

class TriageResponse(BaseModel):
    ticket_id: str
    extracted_signals: ExtractedSignals
    past_cases: List[PrecedentCard]
    active_cases: List[PrecedentCard]
    bugs: List[PrecedentCard]
    playbooks: List[PrecedentCard]
    triage_summary: str        # 2-3 sentence LLM synthesis
```

### 6.3 Triage Router

```python
# backend/routers/triage.py

from fastapi import APIRouter
from models.schemas import TriageRequest, TriageResponse
from services.signal_extractor import extract_signals
from services.retriever import multi_source_retrieve
from services.ranker import rank_results
from services.synthesizer import synthesize

router = APIRouter()

@router.post("/triage", response_model=TriageResponse)
async def triage(request: TriageRequest):
    # Stage 1: Extract signals
    signals = await extract_signals(request.customer_description, request.product_version)

    # Stage 2: Multi-source parallel retrieval
    raw_results = await multi_source_retrieve(signals, top_k=10)

    # Stage 3: Rank + generate rationale cards
    ranked = await rank_results(raw_results, signals)

    # Stage 4: Generate triage summary
    summary = await synthesize(signals, ranked)

    return TriageResponse(
        ticket_id=request.ticket_id,
        extracted_signals=signals,
        past_cases=ranked["past_cases"],
        active_cases=ranked["active_cases"],
        bugs=ranked["bugs"],
        playbooks=ranked["playbooks"],
        triage_summary=summary,
    )
```

---

## 7. AI/ML Layer – Signal Extraction & Retrieval

### 7.1 Stage 1: Signal Extraction

Uses an LLM with structured output to parse the customer's plain-language description into structured diagnostic attributes.

```python
# backend/services/signal_extractor.py

import google.generativeai as genai
import json

genai.configure(api_key="YOUR_GEMINI_API_KEY")
model = genai.GenerativeModel("gemini-1.5-pro")

EXTRACTION_PROMPT = """
You are a technical support signal extractor.
Given a customer support ticket description, extract structured diagnostic signals.

Return ONLY valid JSON matching this schema:
{{
  "symptoms": ["list", "of", "symptoms"],
  "component": "affected component name",
  "product_version": "version string or 'unknown'",
  "environment": "OS/infra details or 'unknown'",
  "recent_changes": ["list of recent changes mentioned"],
  "error_signatures": ["specific error messages or codes"]
}}

Customer description:
{description}

Additional metadata: version={version}
"""

async def extract_signals(description: str, version: str = None) -> dict:
    prompt = EXTRACTION_PROMPT.format(description=description, version=version or "unknown")
    response = model.generate_content(prompt)
    signals = json.loads(response.text.strip("```json\n").strip("```"))
    return signals
```

### 7.2 Stage 2: Multi-Source Retrieval

```python
# backend/services/retriever.py

import asyncio
from db.vector_store import VectorStore

vs = VectorStore()

async def search_source(query: str, source_type: str, filters: dict, top_k: int) -> list:
    return vs.search(
        query=query,
        source_type=source_type,
        filters=filters,
        top_k=top_k
    )

async def multi_source_retrieve(signals: dict, top_k: int = 10) -> dict:
    query = " ".join(signals["symptoms"] + [signals["component"]] + signals["error_signatures"])
    version = signals.get("product_version", "")
    
    # Run all 4 searches in parallel
    past, active, bugs, playbooks = await asyncio.gather(
        search_source(query, "past_case", {}, top_k),
        search_source(query, "active_case", {}, top_k),
        search_source(query, "bug", {}, top_k),
        search_source(query, "playbook", {}, top_k),
    )
    return {"past_cases": past, "active_cases": active, "bugs": bugs, "playbooks": playbooks}
```

### 7.3 Vector Store (ChromaDB)

```python
# backend/db/vector_store.py

import chromadb
from chromadb.utils import embedding_functions

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.ef = embedding_functions.GoogleGenerativeAiEmbeddingFunction(
            api_key="YOUR_GEMINI_API_KEY",
            model_name="models/text-embedding-004"
        )
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            embedding_function=self.ef
        )

    def add(self, id: str, text: str, metadata: dict):
        self.collection.add(documents=[text], ids=[id], metadatas=[metadata])

    def search(self, query: str, source_type: str, filters: dict, top_k: int) -> list:
        where = {"source_type": source_type}
        where.update(filters)
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where
        )
        return self._format(results)

    def _format(self, results) -> list:
        items = []
        for i, doc_id in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i]
            dist = results["distances"][0][i]
            items.append({**meta, "semantic_score": 1 - dist})
        return items
```

### 7.4 Stage 3: Ranking

```python
# backend/services/ranker.py

import google.generativeai as genai
import json

model = genai.GenerativeModel("gemini-1.5-pro")

RATIONALE_PROMPT = """
You are a support triage expert. Given an incoming ticket's extracted signals and a matched knowledge item, generate:
1. A "why_matched" explanation (1-2 sentences)
2. Any version mismatch warnings
3. 3-5 concrete next-step actions extracted from the resolution

Signals: {signals}
Matched item: {item}

Return JSON: {{"why_matched": "...", "version_warning": "..." or null, "key_steps": ["step1", "step2", ...]}}
"""

def compute_score(item: dict, signals: dict) -> float:
    semantic = item.get("semantic_score", 0)
    version_bonus = 0.15 if item.get("product_version") == signals.get("product_version") else 0
    quality = item.get("confidence_weight", 0.5)
    return round(min(semantic * 0.6 + quality * 0.25 + version_bonus + 0.15, 1.0), 3)

async def rank_results(raw: dict, signals: dict) -> dict:
    ranked = {}
    for category, items in raw.items():
        cards = []
        for item in items:
            score = compute_score(item, signals)
            prompt = RATIONALE_PROMPT.format(signals=json.dumps(signals), item=json.dumps(item))
            resp = model.generate_content(prompt)
            rationale = json.loads(resp.text.strip("```json\n").strip("```"))
            cards.append({
                **item,
                "relevance_score": score,
                "confidence_label": "High" if score > 0.75 else "Medium" if score > 0.5 else "Low",
                "why_matched": rationale["why_matched"],
                "version_warning": rationale.get("version_warning"),
                "key_steps": rationale.get("key_steps", []),
                "version_match": item.get("product_version") == signals.get("product_version"),
            })
        ranked[category] = sorted(cards, key=lambda x: x["relevance_score"], reverse=True)[:5]
    return ranked
```

### 7.5 Stage 4: Grounded Synthesis

```python
# backend/services/synthesizer.py

import google.generativeai as genai
import json

model = genai.GenerativeModel("gemini-1.5-pro")

SYNTHESIS_PROMPT = """
You are a support triage summarizer. Based on the extracted signals and top matches found, write a 2-3 sentence triage summary for the TSR that:
- Identifies the most likely root cause
- Calls out any active concurrent incidents
- Recommends the first action to take

Do NOT invent information not present in the matches. If no strong match exists, say so.

Signals: {signals}
Top matches: {top_matches}
"""

async def synthesize(signals: dict, ranked: dict) -> str:
    top = []
    for items in ranked.values():
        if items:
            top.append(items[0])
    prompt = SYNTHESIS_PROMPT.format(signals=json.dumps(signals), top_matches=json.dumps(top[:4]))
    resp = model.generate_content(prompt)
    return resp.text.strip()
```

---

## 8. Frontend – TSR Triage Interface

### 8.1 Main App Component

```tsx
// frontend/src/App.tsx

import { useState } from "react";
import TicketInput from "./components/TicketInput";
import SignalPanel from "./components/SignalPanel";
import ResultsWorkspace from "./components/ResultsWorkspace";
import { triageTicket } from "./api/triageApi";
import type { TriageResponse } from "./types";

export default function App() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<TriageResponse | null>(null);

  const handleSubmit = async (ticketId: string, description: string, version: string) => {
    setLoading(true);
    const data = await triageTicket({ ticket_id: ticketId, customer_description: description, product_version: version });
    setResult(data);
    setLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <h1 className="text-2xl font-bold text-blue-800 mb-4">
        Case Intelligence & Precedent Finder
      </h1>
      <TicketInput onSubmit={handleSubmit} loading={loading} />
      {result && (
        <>
          <SignalPanel signals={result.extracted_signals} summary={result.triage_summary} />
          <ResultsWorkspace result={result} />
        </>
      )}
    </div>
  );
}
```

### 8.2 Precedent Card Component

```tsx
// frontend/src/components/PrecedentCard.tsx

import type { PrecedentCard as PCard } from "../types";

const badgeColor: Record<string, string> = {
  past_case: "bg-purple-100 text-purple-800",
  active_case: "bg-red-100 text-red-800",
  bug: "bg-orange-100 text-orange-800",
  playbook: "bg-green-100 text-green-800",
};

export default function PrecedentCard({ card }: { card: PCard }) {
  return (
    <div className="border rounded-xl p-4 bg-white shadow-sm mb-3">
      <div className="flex justify-between items-start mb-2">
        <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${badgeColor[card.source_type]}`}>
          {card.source_type.replace("_", " ").toUpperCase()}
        </span>
        <div className="flex items-center gap-2">
          {!card.version_match && (
            <span className="text-xs text-yellow-600 bg-yellow-50 px-2 py-0.5 rounded-full">
              Version Mismatch
            </span>
          )}
          <span className={`text-xs font-bold ${card.confidence_label === "High" ? "text-green-600" : card.confidence_label === "Medium" ? "text-yellow-600" : "text-red-500"}`}>
            {card.confidence_label} ({(card.relevance_score * 100).toFixed(0)}%)
          </span>
        </div>
      </div>

      <h3 className="font-semibold text-gray-900 mb-1">{card.id} – {card.title}</h3>
      <p className="text-sm text-gray-500 italic mb-2">Why matched: {card.why_matched}</p>

      {card.version_warning && (
        <div className="text-xs text-yellow-700 bg-yellow-50 border border-yellow-200 rounded p-2 mb-2">
          {card.version_warning}
        </div>
      )}

      {card.key_steps.length > 0 && (
        <div className="mt-2">
          <p className="text-xs font-semibold text-gray-700 mb-1">Next Steps:</p>
          <ol className="list-decimal list-inside text-sm text-gray-700 space-y-1">
            {card.key_steps.map((step, i) => <li key={i}>{step}</li>)}
          </ol>
        </div>
      )}

      <div className="mt-2 flex gap-2">
        <button className="text-xs px-3 py-1 bg-green-50 text-green-700 border border-green-200 rounded hover:bg-green-100">
          Helpful / Confirmed Fix
        </button>
        <button className="text-xs px-3 py-1 bg-blue-50 text-blue-700 border border-blue-200 rounded hover:bg-blue-100">
          Link Duplicate Case
        </button>
        <button className="text-xs px-3 py-1 bg-red-50 text-red-700 border border-red-200 rounded hover:bg-red-100">
          Flag Gap
        </button>
      </div>
    </div>
  );
}
```

### 8.3 Results Workspace

```tsx
// frontend/src/components/ResultsWorkspace.tsx

import PrecedentCard from "./PrecedentCard";
import type { TriageResponse } from "../types";

const CATEGORIES = [
  { key: "active_cases", label: "Active Current Cases", color: "border-red-400" },
  { key: "bugs", label: "Known Engineering Bugs", color: "border-orange-400" },
  { key: "playbooks", label: "Recommended Playbooks", color: "border-green-400" },
  { key: "past_cases", label: "Past Resolved Cases", color: "border-purple-400" },
];

export default function ResultsWorkspace({ result }: { result: TriageResponse }) {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
      {CATEGORIES.map(({ key, label, color }) => (
        <div key={key} className={`border-t-4 ${color} rounded-xl bg-white shadow p-4`}>
          <h2 className="font-bold text-gray-800 mb-3">{label}</h2>
          {(result as any)[key].length === 0
            ? <p className="text-sm text-gray-400 italic">No matches found.</p>
            : (result as any)[key].map((card: any) => <PrecedentCard key={card.id} card={card} />)
          }
        </div>
      ))}
    </div>
  );
}
```

---

## 9. Step-by-Step Implementation

### Step 1: Environment Setup

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install fastapi uvicorn google-generativeai chromadb pydantic langchain

# Frontend
cd ../frontend
npm create vite@latest . -- --template react-ts
npm install
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
npm install axios
```

### Step 2: Configure API Keys

Create `backend/.env`:
```
GEMINI_API_KEY=your_google_gemini_api_key
```

Load in code:
```python
from dotenv import load_dotenv
import os
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
```

### Step 3: Prepare Seed Data

Populate the 4 JSON files in `backend/data/` with **at least 15–20 items each** covering:
- Multiple product versions (v4.1, v4.2, v4.3)
- Multiple components (Gateway, Auth, Reporting, Batch Worker)
- Varied resolution statuses (confirmed, unverified, in_progress)
- Realistic symptom vocabulary

### Step 4: Run Ingestion

```bash
cd backend
python -c "from db.ingestion import ingest_all; ingest_all()"
```

### Step 5: Start Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### Step 6: Start Frontend

```bash
cd frontend
npm run dev
```

App runs at `http://localhost:5173`

### Step 7: Test the Three Required Scenarios

**Scenario 1 – Historical Case + Playbook:**
Input: `"Our nightly reports are hanging during export after last night's gateway upgrade to v4.2"`

Expected: Bug BUG-3312 + Playbook PB-109 surfaced with High confidence.

**Scenario 2 – Active Incident Detection:**
Input: Same symptom as an open case in `active_cases.json`

Expected: Active Case card appears with red banner warning TSR of concurrent investigation.

**Scenario 3 – Version Mismatch / Novel Issue:**
Input: Symptom matching only v4.1 cases but customer is on v4.3

Expected: Version mismatch warning shown; Low-confidence fallback playbook surfaced; no fabricated fix.

---

## 10. API Reference

### `POST /api/triage`

**Request:**
```json
{
  "ticket_id": "CASE-9104",
  "customer_description": "Since upgrading to v4.2, batch syncs stall at 80% with timeout...",
  "product_version": "v4.2",
  "severity": "2"
}
```

**Response:**
```json
{
  "ticket_id": "CASE-9104",
  "extracted_signals": {
    "symptoms": ["batch sync stall at 80%", "timeout warning"],
    "component": "Gateway",
    "product_version": "v4.2",
    "environment": "unknown",
    "recent_changes": ["gateway upgrade to v4.2"],
    "error_signatures": ["timeout warning"]
  },
  "past_cases": [...],
  "active_cases": [...],
  "bugs": [...],
  "playbooks": [...],
  "triage_summary": "This matches a known connection pool exhaustion bug in v4.2 (BUG-3312). An active peer case (CASE-9088) is under investigation. Recommended first action: apply the BATCH_WORKER_POOL=20 workaround from PB-109."
}
```

### `POST /api/feedback`

```json
{
  "ticket_id": "CASE-9104",
  "item_id": "BUG-3312",
  "feedback_type": "confirmed_fix"
}
```

---

## 11. Evaluation & Test Scenarios

### Edge Case Coverage Matrix

| Scenario | Input | Expected Behavior | Pass Criteria |
|----------|-------|-------------------|---------------|
| Symptom-to-Root-Cause Mismatch | "Reports hang on export after update" | Semantic match to "Thread-pool starvation in CSV serializer" | Bug surfaced with High/Medium confidence |
| Concurrent Active Incident | Same symptom as CASE-9088 (open) | Active case card shown with peer-TSR alert | Active case appears in `active_cases` section |
| Version Mismatch | Customer on v4.3, best match is v4.1 | Version mismatch warning shown | Yellow "Version Mismatch" badge on card |
| Unverified Historical Ticket | Ticket closed "no response" | Lower confidence score than confirmed playbook | confidence_weight penalized; Low label |
| Novel Issue / No Match | Completely new symptom with zero historical precedent | Low-confidence diagnostic playbook, no fabricated fix | No High-confidence card; transparent "Low" label |

---

## 12. Deployment

### Google Cloud Run

```bash
# Build and push Docker image
docker build -t gcr.io/YOUR_PROJECT/case-intelligence-api ./backend
docker push gcr.io/YOUR_PROJECT/case-intelligence-api

# Deploy
gcloud run deploy case-intelligence-api \
  --image gcr.io/YOUR_PROJECT/case-intelligence-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your_key

# Frontend: deploy to Firebase Hosting or Cloud Run
cd frontend && npm run build
firebase deploy --only hosting
```

### `backend/Dockerfile`

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

---

## 13. Architecture Diagram (Mermaid)

```mermaid
flowchart TD
    A[Customer Ticket\nPlain Language] --> B[Stage 1: Signal Extraction\nGemini LLM + JSON schema]
    B --> C{Extracted Signals\nSymptoms, Version,\nComponent, Errors}

    C --> D[Stage 2: Parallel Multi-Source Search]

    D --> E[ChromaDB\nVector Search]
    E --> E1[Past Resolved Cases]
    E --> E2[Active Open Cases]
    E --> E3[Engineering Bugs]
    E --> E4[Playbooks]

    E1 & E2 & E3 & E4 --> F[Stage 3: Hybrid Ranking\nSemantic + Version + Quality Score]
    F --> G[Gemini LLM\nRationale Generation\nWhy Matched + Key Steps]
    G --> H[Stage 4: Triage Summary\nGrounded Synthesis]
    H --> I[TSR Interface\nCategorized Precedent Cards\nFeedback Loop]

    I --> J{TSR Actions}
    J --> J1[Confirm Fix]
    J --> J2[Link Duplicate]
    J --> J3[Flag Gap]
```

---

## Quick Reference Commands

```bash
# Backend dev
cd backend && uvicorn main:app --reload

# Frontend dev
cd frontend && npm run dev

# Re-ingest data
cd backend && python -c "from db.ingestion import ingest_all; ingest_all()"

# Run tests
cd backend && pytest tests/

# Build frontend
cd frontend && npm run build
```

---

*Built for the Case Intelligence & Precedent Finder Hackathon | Google Cloud*
