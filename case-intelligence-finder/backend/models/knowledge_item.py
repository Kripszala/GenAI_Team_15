# backend/models/knowledge_item.py

from dataclasses import dataclass, field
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
    id: str                              # e.g., CASE-9088, BUG-3312, PB-109
    source_type: SourceType
    title: str
    description: str                     # Full text for embedding
    component: str                       # e.g., "Gateway", "Batch Worker"
    product_version: str                 # e.g., "v4.2"
    environment: Optional[str]           # e.g., "Linux, Kubernetes"
    symptoms: List[str]                  # Extracted symptom tags
    resolution: Optional[str]           # Verified fix or workaround
    resolution_status: ResolutionStatus
    created_at: str
    closed_at: Optional[str]
    assigned_tsr: Optional[str]
    tags: List[str]
    confidence_weight: float             # Pre-computed quality weight (0.0–1.0)

    def to_embedding_text(self) -> str:
        """Generates the text string used for embedding."""
        symptom_str = ", ".join(self.symptoms)
        tag_str = ", ".join(self.tags)
        return (
            f"{self.title}. "
            f"{self.description}. "
            f"Component: {self.component}. "
            f"Version: {self.product_version}. "
            f"Symptoms: {symptom_str}. "
            f"Tags: {tag_str}."
        )

    def to_dict(self) -> dict:
        """Converts the dataclass to a plain dict (ChromaDB metadata safe)."""
        return {
            "id": self.id,
            "source_type": self.source_type.value,
            "title": self.title,
            "description": self.description,
            "component": self.component,
            "product_version": self.product_version,
            "environment": self.environment or "",
            "symptoms": self.symptoms,
            "resolution": self.resolution or "",
            "resolution_status": self.resolution_status.value,
            "created_at": self.created_at,
            "closed_at": self.closed_at or "",
            "assigned_tsr": self.assigned_tsr or "",
            "tags": self.tags,
            "confidence_weight": self.confidence_weight,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "KnowledgeItem":
        """Creates a KnowledgeItem from a dictionary (e.g., loaded from JSON)."""
        return cls(
            id=data["id"],
            source_type=SourceType(data["source_type"]),
            title=data["title"],
            description=data["description"],
            component=data["component"],
            product_version=data["product_version"],
            environment=data.get("environment"),
            symptoms=data.get("symptoms", []),
            resolution=data.get("resolution"),
            resolution_status=ResolutionStatus(data["resolution_status"]),
            created_at=data["created_at"],
            closed_at=data.get("closed_at"),
            assigned_tsr=data.get("assigned_tsr"),
            tags=data.get("tags", []),
            confidence_weight=data.get("confidence_weight", 0.5),
        )
