# backend/db/ingestion.py

import json
import sys
from pathlib import Path

# Allow running directly: python -c "from db.ingestion import ingest_all; ingest_all()"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from db.vector_store import VectorStore
from db.metadata_store import MetadataStore


DATA_FILES = [
    "sample_cases.json",
    "active_cases.json",
    "bugs.json",
    "playbooks.json",
]


def build_embedding_text(item: dict) -> str:
    """Compose the text that will be embedded for semantic search."""
    symptoms = ", ".join(item.get("symptoms", []))
    tags = ", ".join(item.get("tags", []))
    return (
        f"{item['title']}. "
        f"{item['description']}. "
        f"Component: {item.get('component', '')}. "
        f"Version: {item.get('product_version', '')}. "
        f"Symptoms: {symptoms}. "
        f"Tags: {tags}."
    )


def ingest_all(data_dir: str = "data", reset: bool = False) -> None:
    """
    Ingest all 4 knowledge-source JSON files into the vector store + metadata store.

    Args:
        data_dir: Path (relative to backend/) to the data folder.
        reset: If True, wipes the vector store before ingestion.
    """
    vs = VectorStore()
    ms = MetadataStore()

    if reset:
        print("Resetting vector store…")
        vs.reset()

    data_path = Path(data_dir)
    if not data_path.exists():
        raise FileNotFoundError(f"Data directory not found: {data_path.resolve()}")

    total = 0
    for filename in DATA_FILES:
        file_path = data_path / filename
        if not file_path.exists():
            print(f"  [SKIP] {filename} not found — skipping.")
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            items = json.load(f)

        count = 0
        for item in items:
            text = build_embedding_text(item)
            vs.add(id=item["id"], text=text, metadata=item)
            ms.insert(item)
            count += 1

        print(f"  [OK]   {filename}: {count} items ingested.")
        total += count

    print(f"\nIngestion complete — {total} items total.")
    print(f"Vector store size: {vs.count()} | Metadata store size: {ms.count()}")


if __name__ == "__main__":
    ingest_all()
