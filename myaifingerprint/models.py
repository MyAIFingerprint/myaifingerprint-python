"""Response models for MyAIFingerprint SDK."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Entity:
    """A public entity tracked by MyAIFingerprint."""

    id: str
    name: str
    slug: str
    entity_type: str
    city: str | None = None
    country: str | None = None
    audit_count: int = 0
    visibility_score: int | None = None
    status: str = "active"
    created_at: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> Entity:
        return cls(
            id=d.get("id", ""),
            name=d.get("entity_name", d.get("name", "")),
            slug=d.get("slug", ""),
            entity_type=d.get("entity_type", ""),
            city=d.get("city"),
            country=d.get("country"),
            audit_count=d.get("audit_count", 0),
            visibility_score=d.get("visibility_score"),
            status=d.get("status", "active"),
            created_at=d.get("created_at"),
        )


@dataclass
class Snapshot:
    """A single model's response from an audit run."""

    id: str
    model: str
    audit_date: str
    visibility: int | None = None
    accuracy: int | None = None
    raw_response: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d: dict) -> Snapshot:
        return cls(
            id=d.get("id", ""),
            model=d.get("model_queried", d.get("model", "")),
            audit_date=d.get("audit_date", d.get("created_at", "")),
            visibility=d.get("visibility_score"),
            accuracy=d.get("accuracy_score"),
            raw_response=d.get("parsed_response", {}),
        )


@dataclass
class ConsensusResult:
    """Multi-model consensus synthesis (Gemini-powered)."""

    id: str
    entity_id: str
    gemini_analysis: dict = field(default_factory=dict)
    visibility_score: int | None = None
    accuracy_score: int | None = None
    sources: list[str] = field(default_factory=list)
    models_found: int = 0
    network: list[dict] = field(default_factory=list)
    created_at: str | None = None

    @property
    def identity(self) -> str:
        return self.gemini_analysis.get("IDENTITY", "")

    @property
    def consensus_page(self) -> str:
        return self.gemini_analysis.get("AI_CONSENSUS_PAGE", "")

    @property
    def reputation(self) -> dict:
        return self.gemini_analysis.get("REPUTATION", {})

    @classmethod
    def from_dict(cls, d: dict) -> ConsensusResult:
        ga = d.get("consensus_answers", d.get("gemini_analysis", {}))
        if isinstance(ga, str):
            ga = {}
        return cls(
            id=d.get("id", d.get("consensus_id", "")),
            entity_id=d.get("entity_id", ""),
            gemini_analysis=ga,
            visibility_score=d.get("composite_visibility"),
            accuracy_score=d.get("composite_accuracy"),
            sources=d.get("sources", []),
            models_found=d.get("models_found", 0),
            network=d.get("grok_connections", []),
            created_at=d.get("created_at"),
        )


@dataclass
class Mutation:
    """A detected perception change between audit runs."""

    field: str
    old_value: Any = None
    new_value: Any = None
    delta: float | None = None
    detected_at: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> Mutation:
        return cls(
            field=d.get("field", ""),
            old_value=d.get("old_value"),
            new_value=d.get("new_value"),
            delta=d.get("delta"),
            detected_at=d.get("detected_at"),
        )


@dataclass
class TimelineEntry:
    """A point-in-time audit snapshot with consensus."""

    snapshot_id: str
    audit_date: str
    visibility: int | None = None
    accuracy: int | None = None
    models_queried: int = 0
    is_latest: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> TimelineEntry:
        return cls(
            snapshot_id=d.get("id", ""),
            audit_date=d.get("audit_date", d.get("created_at", "")),
            visibility=d.get("visibility"),
            accuracy=d.get("accuracy"),
            models_queried=d.get("models_queried", 0),
            is_latest=d.get("is_latest", False),
        )


@dataclass
class AuditResult:
    """Complete audit result — the main thing you get back."""

    entity: Entity
    consensus: ConsensusResult
    snapshots: list[Snapshot] = field(default_factory=list)
    total_cost: float = 0.0
    models_queried: int = 0
    success: bool = True

    @property
    def visibility_score(self) -> int | None:
        return self.consensus.visibility_score

    @property
    def identity(self) -> str:
        return self.consensus.identity

    @property
    def network(self) -> list[dict]:
        return self.consensus.network

    @classmethod
    def from_dict(cls, d: dict) -> AuditResult:
        entity_data = d.get("entity", d)
        consensus_data = d.get("consensus", d)
        snapshots_data = d.get("snapshots", [])
        return cls(
            entity=Entity.from_dict(entity_data) if isinstance(entity_data, dict) else Entity(id="", name="", slug="", entity_type=""),
            consensus=ConsensusResult.from_dict(consensus_data) if isinstance(consensus_data, dict) else ConsensusResult(id="", entity_id=""),
            snapshots=[Snapshot.from_dict(s) for s in snapshots_data],
            total_cost=d.get("total_cost", 0.0),
            models_queried=d.get("models_queried", 0),
            success=d.get("success", True),
        )


@dataclass
class BrowseResult:
    """Paginated browse/search result."""

    items: list[Entity]
    total: int = 0
    page: int = 1
    per_page: int = 50
    total_pages: int = 1

    @classmethod
    def from_dict(cls, d: dict) -> BrowseResult:
        return cls(
            items=[Entity.from_dict(e) for e in d.get("items", [])],
            total=d.get("total", 0),
            page=d.get("page", 1),
            per_page=d.get("per_page", 50),
            total_pages=d.get("total_pages", 1),
        )


@dataclass
class Stats:
    """Platform statistics."""

    total_entities: int = 0
    total_audits: int = 0
    models_active: int = 0

    @classmethod
    def from_dict(cls, d: dict) -> Stats:
        return cls(
            total_entities=d.get("total_entities", d.get("entity_count", 0)),
            total_audits=d.get("total_audits", d.get("audit_count", 0)),
            models_active=d.get("models_active", 0),
        )
