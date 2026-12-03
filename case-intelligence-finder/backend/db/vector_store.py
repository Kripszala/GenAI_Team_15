# backend/db/vector_store.py
# ChromaDB with TCS GenAI Lab custom embedding function (OpenAI-compatible API)

import os
import json
import httpx
import chromadb
from chromadb import EmbeddingFunction, Documents, Embeddings
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()


class TCSEmbeddingFunction(EmbeddingFunction):
    def __init__(self):
        self._client = OpenAI(
            api_key=os.getenv("TCS_API_KEY", ""),
            base_url=os.getenv("TCS_BASE_URL", "https://genailab.tcs.in/v1"),
            http_client=httpx.Client(verify=False),
        )
        self._model = os.getenv("EMBEDDING_MODEL", "azure/genailab-maas-text-embedding-3-large")

    def __call__(self, input: Documents) -> Embeddings:
        response = self._client.embeddings.create(
            model=self._model,
            input=list(input),
        )
        return [item.embedding for item in response.data]


class VectorStore:
    def __init__(self, persist_path: str = None):
        path = persist_path or os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.client = chromadb.PersistentClient(path=path)
        self.ef = TCSEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            embedding_function=self.ef,
            metadata={"hnsw:space": "cosine"},
        )

    # ── Write ────────────────────────────────────────────────────────────────

    def add(self, id: str, text: str, metadata: dict) -> None:
        safe_meta = self._sanitize_metadata(metadata)
        self.collection.upsert(documents=[text], ids=[id], metadatas=[safe_meta])

    def _sanitize_metadata(self, metadata: dict) -> dict:
        result = {}
        for k, v in metadata.items():
            if isinstance(v, (list, dict)):
                result[k] = json.dumps(v)
            elif v is None:
                result[k] = ""
            else:
                result[k] = v
        return result

    # ── Read ─────────────────────────────────────────────────────────────────

    def search(
        self,
        query: str,
        source_type: str,
        filters: Optional[Dict[str, Any]] = None,
        top_k: int = 10,
    ) -> List[Dict[str, Any]]:
        where: Dict[str, Any] = {"source_type": source_type}
        if filters:
            where.update(filters)

        available = self._count_by_type(source_type)
        if available == 0:
            return []

        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=min(top_k, available),
                where=where,
            )
            return self._format(results)
        except Exception as e:
            err = str(e)
            if "429" in err or "Budget" in err or "budget" in err or "rate" in err.lower():
                print(f"[VectorStore] API quota exceeded — using keyword fallback for {source_type}")
                return self._keyword_search(query, source_type, top_k)
            print(f"[VectorStore] search error ({source_type}): {e}")
            return []

    def _keyword_search(self, query: str, source_type: str, top_k: int) -> List[Dict[str, Any]]:
        """BM25-style keyword fallback when embedding API is unavailable."""
        try:
            result = self.collection.get(
                where={"source_type": source_type},
                include=["documents", "metadatas"],
            )
        except Exception as e:
            print(f"[VectorStore] keyword fallback get error ({source_type}): {e}")
            return []

        if not result["ids"]:
            return []

        # Tokenize query
        stop = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "at",
                "to", "of", "and", "or", "for", "with", "our", "we", "i", "it",
                "this", "that", "have", "has", "had", "be", "been", "by", "from"}
        query_terms = [t for t in query.lower().split() if len(t) > 2 and t not in stop]

        scored = []
        for i, doc_id in enumerate(result["ids"]):
            doc_text = (result["documents"][i] or "").lower()
            meta = result["metadatas"][i] or {}

            # Term frequency score
            tf = sum(doc_text.count(t) for t in query_terms)
            # Presence score (penalise long docs less via log-normalisation)
            presence = sum(1 for t in query_terms if t in doc_text)
            doc_len = max(len(doc_text.split()), 1)
            score = (presence / max(len(query_terms), 1)) * 0.5 + min(tf / doc_len * 10, 0.3)

            scored.append((doc_id, meta, min(score, 0.80), result["documents"][i]))

        scored.sort(key=lambda x: x[2], reverse=True)

        items = []
        for doc_id, meta, score, doc in scored[:top_k]:
            meta_copy = dict(meta)
            for field in ("symptoms", "tags", "key_steps"):
                if field in meta_copy and isinstance(meta_copy[field], str):
                    try:
                        meta_copy[field] = json.loads(meta_copy[field])
                    except (json.JSONDecodeError, TypeError):
                        meta_copy[field] = []
            items.append({**meta_copy, "id": doc_id, "semantic_score": score})

        return items

    def _count_by_type(self, source_type: str) -> int:
        try:
            result = self.collection.get(where={"source_type": source_type})
            return len(result["ids"])
        except Exception:
            return 0

    def _format(self, results: dict) -> List[Dict[str, Any]]:
        items = []
        for i, doc_id in enumerate(results["ids"][0]):
            meta = dict(results["metadatas"][0][i])
            dist = results["distances"][0][i]
            for field in ("symptoms", "tags", "key_steps"):
                if field in meta and isinstance(meta[field], str):
                    try:
                        meta[field] = json.loads(meta[field])
                    except (json.JSONDecodeError, TypeError):
                        meta[field] = []
            items.append({**meta, "id": doc_id, "semantic_score": max(0.0, 1.0 - dist)})
        return items

    # ── Utility ──────────────────────────────────────────────────────────────

    def count(self) -> int:
        return self.collection.count()

    def reset(self) -> None:
        self.client.delete_collection("knowledge_base")
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            embedding_function=self.ef,
            metadata={"hnsw:space": "cosine"},
        )
