# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from routers import triage, feedback

app = FastAPI(
    title="Case Intelligence & Precedent Finder API",
    description=(
        "AI-assisted triage service for Technical Support Representatives. "
        "Extracts diagnostic signals from customer tickets and retrieves ranked precedents "
        "from historical cases, active incidents, engineering bugs, and playbooks."
    ),
    version="1.0.0",
)

# Allow requests from the Vite dev server and any deployed frontend origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Tighten to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(triage.router,   prefix="/api", tags=["Triage"])
app.include_router(feedback.router, prefix="/api", tags=["Feedback"])


@app.get("/", tags=["Health"])
async def root():
    """Redirect root to the web app."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/app", tags=["UI"])
async def ui():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
