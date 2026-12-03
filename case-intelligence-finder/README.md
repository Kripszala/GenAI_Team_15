# Case Intelligence & Precedent Finder

> AI-assisted triage for Technical Support Representatives — powered by Google Gemini 1.5 Pro + ChromaDB

---

## What It Does

Paste a customer's problem description → get ranked precedent cards from 4 knowledge sources simultaneously:

| Source | Purpose |
|--------|---------|
| 🟣 Past Resolved Cases | Historical fixes with confirmed outcomes |
| 🔴 Active Open Cases | Concurrent peer investigations (avoid duplicate work) |
| 🟠 Known Engineering Bugs | Triaged bug records with known workarounds |
| 🟢 Playbooks | Official runbooks with step-by-step actions |

Each card shows: **why it matched**, a **confidence score**, **version mismatch warnings**, and **extracted next steps**.

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Google Gemini API key ([get one at ai.google.dev](https://ai.google.dev))

### 1. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate    # Mac/Linux
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### 3. Ingest Seed Data

```bash
cd backend
python -c "from db.ingestion import ingest_all; ingest_all()"
```

Expected output:
```
  [OK]   sample_cases.json: 15 items ingested.
  [OK]   active_cases.json: 15 items ingested.
  [OK]   bugs.json: 16 items ingested.
  [OK]   playbooks.json: 15 items ingested.

Ingestion complete — 61 items total.
```

### 4. Start Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

API docs at: [http://localhost:8000/docs](http://localhost:8000/docs)

### 5. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

App at: [http://localhost:5173](http://localhost:5173)

---

## Test Scenarios

Use the **Quick test** buttons in the UI or POST directly to `/api/triage`:

### Scenario 1 — Historical Case + Playbook
```json
{
  "ticket_id": "CASE-9104",
  "customer_description": "Our nightly reports are hanging during export after last night's gateway upgrade to v4.2. Jobs stall at 80% with timeout warnings.",
  "product_version": "v4.2"
}
```
**Expected:** BUG-3312 + PB-109 surfaced with High confidence.

### Scenario 2 — Active Incident Detection
```json
{
  "ticket_id": "CASE-9105",
  "customer_description": "Same batch sync hang as described, batch jobs freeze at 80% timeout warnings, v4.2 gateway.",
  "product_version": "v4.2"
}
```
**Expected:** CASE-9088 appears in Active Cases with 🔴 badge.

### Scenario 3 — Version Mismatch
```json
{
  "ticket_id": "CASE-9106",
  "customer_description": "Batch sync stalling with timeout errors after upgrade from v4.1.",
  "product_version": "v4.3"
}
```
**Expected:** Version mismatch badges on v4.1/v4.2 matches; Low confidence; no fabricated fix.

---

## API Reference

### `POST /api/triage`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ticket_id` | string | ✓ | Unique ticket identifier |
| `customer_description` | string | ✓ | Plain-language problem description |
| `product_version` | string | | e.g. `"v4.2"` |
| `component` | string | | e.g. `"Gateway"` |
| `severity` | string | | `"1"` – `"4"` |

### `POST /api/feedback`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ticket_id` | string | ✓ | Ticket the feedback is for |
| `item_id` | string | ✓ | Precedent card ID (e.g. `"BUG-3312"`) |
| `feedback_type` | string | ✓ | `confirmed_fix` \| `not_helpful` \| `flag_gap` \| `link_duplicate` |
| `notes` | string | | Optional free-text note |

---

## Project Structure

```
case-intelligence-finder/
├── backend/
│   ├── main.py                   FastAPI entry point
│   ├── routers/
│   │   ├── triage.py             POST /api/triage
│   │   └── feedback.py           POST /api/feedback
│   ├── services/
│   │   ├── signal_extractor.py   Stage 1: LLM signal extraction
│   │   ├── retriever.py          Stage 2: Parallel vector search
│   │   ├── ranker.py             Stage 3: Hybrid scoring + rationale
│   │   └── synthesizer.py        Stage 4: Grounded summary
│   ├── db/
│   │   ├── vector_store.py       ChromaDB wrapper
│   │   ├── metadata_store.py     SQLite metadata store
│   │   └── ingestion.py          Data ingestion pipeline
│   ├── models/
│   │   ├── knowledge_item.py     KnowledgeItem dataclass
│   │   └── schemas.py            Pydantic request/response schemas
│   ├── data/
│   │   ├── bugs.json             16 engineering bug records
│   │   ├── playbooks.json        15 official playbooks
│   │   ├── sample_cases.json     15 historical resolved cases
│   │   └── active_cases.json     15 active open cases
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx               Root component
│   │   ├── components/
│   │   │   ├── TicketInput.tsx   Case intake form
│   │   │   ├── SignalPanel.tsx   Extracted signals display
│   │   │   ├── PrecedentCard.tsx Result card with rationale
│   │   │   ├── ResultsWorkspace.tsx  4-column results grid
│   │   │   └── FeedbackButtons.tsx   TSR feedback actions
│   │   ├── api/triageApi.ts      Axios API client
│   │   └── types/index.ts        TypeScript interfaces
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── edge_case_matrix.md
└── README.md
```

---

## Deployment (Google Cloud Run)

```bash
# Build and push Docker image
docker build -t gcr.io/YOUR_PROJECT/case-intelligence-api ./backend
docker push gcr.io/YOUR_PROJECT/case-intelligence-api

# Deploy backend
gcloud run deploy case-intelligence-api \
  --image gcr.io/YOUR_PROJECT/case-intelligence-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your_key

# Deploy frontend to Firebase Hosting
cd frontend && npm run build
firebase deploy --only hosting
```

---

## Common Commands

```bash
# Start backend in dev mode
cd backend && uvicorn main:app --reload

# Start frontend in dev mode
cd frontend && npm run dev

# Re-ingest all data (after adding items to data/*.json)
cd backend && python -c "from db.ingestion import ingest_all; ingest_all(reset=True)"

# Reset and re-ingest (clears vector store first)
cd backend && python -c "from db.ingestion import ingest_all; ingest_all(reset=True)"
```

---

*Built for the Case Intelligence & Precedent Finder Hackathon | Google Cloud*
