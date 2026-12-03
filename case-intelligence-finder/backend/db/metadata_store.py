# backend/db/metadata_store.py

import sqlite3
import json
from typing import List, Optional, Dict, Any
from pathlib import Path


class MetadataStore:
    """
    SQLite-backed store for structured metadata queries and filtering.
    Complements the vector store for fast keyword/version/component filters.
    """

    def __init__(self, db_path: str = "./metadata.db"):
        self.db_path = db_path
        self._init_db()

    # ── Schema ───────────────────────────────────────────────────────────────

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS knowledge_items (
                    id                 TEXT PRIMARY KEY,
                    source_type        TEXT NOT NULL,
                    title              TEXT NOT NULL,
                    description        TEXT,
                    component          TEXT,
                    product_version    TEXT,
                    environment        TEXT,
                    resolution_status  TEXT,
                    confidence_weight  REAL DEFAULT 0.5,
                    created_at         TEXT,
                    closed_at          TEXT,
                    assigned_tsr       TEXT,
                    tags               TEXT,  -- JSON array
                    symptoms           TEXT,  -- JSON array
                    resolution         TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_source_type
                ON knowledge_items(source_type)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_product_version
                ON knowledge_items(product_version)
            """)
            conn.commit()

    # ── Write ────────────────────────────────────────────────────────────────

    def insert(self, item: dict) -> None:
        """Insert or replace a knowledge item."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO knowledge_items
                    (id, source_type, title, description, component,
                     product_version, environment, resolution_status,
                     confidence_weight, created_at, closed_at, assigned_tsr,
                     tags, symptoms, resolution)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    item.get("id"),
                    item.get("source_type"),
                    item.get("title"),
                    item.get("description"),
                    item.get("component"),
                    item.get("product_version"),
                    item.get("environment"),
                    item.get("resolution_status"),
                    item.get("confidence_weight", 0.5),
                    item.get("created_at"),
                    item.get("closed_at"),
                    item.get("assigned_tsr"),
                    json.dumps(item.get("tags", [])),
                    json.dumps(item.get("symptoms", [])),
                    item.get("resolution"),
                ),
            )
            conn.commit()

    # ── Read ─────────────────────────────────────────────────────────────────

    def query(
        self,
        source_type: Optional[str] = None,
        product_version: Optional[str] = None,
        component: Optional[str] = None,
        resolution_status: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Structured filter query — returns list of item dicts."""
        conditions: List[str] = []
        params: List[Any] = []

        if source_type:
            conditions.append("source_type = ?")
            params.append(source_type)
        if product_version:
            conditions.append("product_version = ?")
            params.append(product_version)
        if component:
            conditions.append("component LIKE ?")
            params.append(f"%{component}%")
        if resolution_status:
            conditions.append("resolution_status = ?")
            params.append(resolution_status)

        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                f"SELECT * FROM knowledge_items {where_clause} ORDER BY confidence_weight DESC",
                params,
            )
            rows = cursor.fetchall()

        result = []
        for row in rows:
            d = dict(row)
            d["tags"] = json.loads(d["tags"] or "[]")
            d["symptoms"] = json.loads(d["symptoms"] or "[]")
            result.append(d)
        return result

    def get_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM knowledge_items WHERE id = ?", (item_id,)
            )
            row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d["tags"] = json.loads(d["tags"] or "[]")
        d["symptoms"] = json.loads(d["symptoms"] or "[]")
        return d

    def count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM knowledge_items")
            return cursor.fetchone()[0]
