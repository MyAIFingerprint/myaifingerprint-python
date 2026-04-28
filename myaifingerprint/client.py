"""MyAIFingerprint API client — sync + async."""

from __future__ import annotations

import os
from typing import Any

import httpx

from myaifingerprint.exceptions import (
    AuditError,
    AuthenticationError,
    MAIFError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from myaifingerprint.models import (
    AuditResult,
    BrowseResult,
    ConsensusResult,
    Entity,
    Mutation,
    Snapshot,
    Stats,
    TimelineEntry,
)

_DEFAULT_BASE = "https://myaifingerprint.com"
_TIMEOUT = 300  # audits can take minutes


# ---------------------------------------------------------------------------
# Sync client
# ---------------------------------------------------------------------------


class MAIF:
    """Synchronous MyAIFingerprint client.

    Usage::

        from myaifingerprint import MAIF

        client = MAIF("your-api-key")
        result = client.audit("Elon Musk")
        print(result.consensus.identity)
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: int = _TIMEOUT,
    ):
        self.api_key = api_key or os.environ.get("MAIF_API_KEY", "")
        self.base_url = (base_url or os.environ.get("MAIF_BASE_URL", _DEFAULT_BASE)).rstrip("/")
        self._http = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers=self._headers(),
        )

    def _headers(self) -> dict:
        h = {"Accept": "application/json"}
        if self.api_key:
            h["X-API-Key"] = self.api_key
        return h

    def close(self) -> None:
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # -- internal helpers ---------------------------------------------------

    def _request(self, method: str, path: str, **kwargs) -> dict:
        resp = self._http.request(method, path, **kwargs)
        return _handle_response(resp)

    def _get(self, path: str, **params) -> dict:
        return self._request("GET", path, params=params)

    def _post(self, path: str, body: dict | None = None) -> dict:
        return self._request("POST", path, json=body)

    # -- public API ---------------------------------------------------------

    # 1. AUDIT — the star of the show
    def audit(
        self,
        entity: str,
        *,
        entity_type: str = "auto",
        city: str | None = None,
        email: str | None = None,
    ) -> AuditResult:
        """Run a full multi-model audit on any public entity.

        Args:
            entity: Name of person, company, or thing to audit.
            entity_type: One of: politician, business, ai_model, creator,
                         public_figure, event, individual, auto (default).
            city: Optional city for local businesses.
            email: Optional email to receive the press release.

        Returns:
            AuditResult with consensus, snapshots, and network map.
        """
        body: dict[str, Any] = {"entity": entity, "entity_type": entity_type}
        if city:
            body["city"] = city
        if email:
            body["email"] = email
        data = self._post("/api/run-single-audit", body)
        return AuditResult.from_dict(data)

    def audit_raw(
        self,
        entity: str,
        *,
        entity_type: str = "auto",
        city: str | None = None,
    ) -> dict:
        """Run audit and return raw snapshots (no consensus).

        Cheaper — skips Gemini synthesis. Use when you want model-level
        responses without the unified analysis.
        """
        body: dict[str, Any] = {"entity": entity, "entity_type": entity_type}
        if city:
            body["city"] = city
        return self._post("/api/run-audit-only", body)

    def consensus(
        self,
        entity_id: str,
        *,
        entity_name: str | None = None,
        snapshot_limit: int = 50,
    ) -> ConsensusResult:
        """Build consensus from existing snapshots.

        Use after audit_raw() or to re-synthesize with new snapshots.
        """
        body: dict[str, Any] = {"entity_id": entity_id, "snapshot_limit": snapshot_limit}
        if entity_name:
            body["entity_name"] = entity_name
        data = self._post("/api/compute-consensus", body)
        return ConsensusResult.from_dict(data)

    # 2. BROWSE + SEARCH
    def browse(
        self,
        entity_type: str = "business",
        *,
        page: int = 1,
        per_page: int = 50,
        sort: str = "views",
    ) -> BrowseResult:
        """Browse the entity directory."""
        data = self._get(
            "/directory/api/browse",
            type=entity_type,
            page=page,
            per_page=per_page,
            sort=sort,
        )
        return BrowseResult.from_dict(data)

    def search(self, query: str, *, page: int = 1) -> BrowseResult:
        """Search entities by name."""
        data = self._get("/directory/api/browse", q=query, page=page)
        return BrowseResult.from_dict(data)

    # 3. TIMELINE — history + drift (the paid moat)
    def timeline(self, entity_id: str) -> list[TimelineEntry]:
        """Get the full audit timeline for an entity.

        Shows every audit run, visibility changes, and model coverage
        over time. This is what makes the API worth paying for —
        one-shot audits are table stakes, history is intelligence.
        """
        data = self._get(f"/api/timeline/{entity_id}")
        return [TimelineEntry.from_dict(s) for s in data.get("snapshots", [])]

    def mutations(self, entity_id: str) -> list[Mutation]:
        """Get perception mutations (drift) between audit runs.

        Detects what changed in how AI models describe the entity.
        """
        data = self._get(f"/api/timeline/{entity_id}/mutations")
        return [Mutation.from_dict(m) for m in data.get("mutations", [])]

    def diff(self, entity_id: str, old_snapshot: str, new_snapshot: str) -> dict:
        """Compare two specific audit snapshots side-by-side."""
        return self._get(
            f"/api/timeline/{entity_id}/diff",
            old=old_snapshot,
            new=new_snapshot,
        )

    # 4. IRT ARTIFACT ENGINE
    def submit_artifact(
        self,
        entity_id: str,
        title: str,
        artifact_date: str,
        *,
        artifact_type: str = "document",
        content_text: str | None = None,
        source_url: str | None = None,
        author_name: str | None = None,
        operator_email: str | None = None,
        tags: list[str] | None = None,
        auto_analyze: bool = False,
    ) -> dict:
        """Submit a dated artifact to the hosted IRT engine.

        Set auto_analyze=True to run intent reconstruction immediately.
        """
        body: dict[str, Any] = {
            "entity_id": entity_id,
            "title": title,
            "artifact_date": artifact_date,
            "artifact_type": artifact_type,
            "auto_analyze": auto_analyze,
        }
        if content_text:
            body["content_text"] = content_text
        if source_url:
            body["source_url"] = source_url
        if author_name:
            body["author_name"] = author_name
        if operator_email:
            body["operator_email"] = operator_email
        if tags:
            body["tags"] = tags
        return self._post("/api/artifacts", body)

    def artifact(self, artifact_id: str) -> dict:
        """Get a single artifact and its IRT analysis."""
        return self._get(f"/api/artifacts/{artifact_id}")

    def artifacts(self, entity_id: str, *, artifact_type: str | None = None, limit: int = 50) -> dict:
        """List artifacts for an entity."""
        params: dict[str, Any] = {"limit": limit}
        if artifact_type:
            params["type"] = artifact_type
        return self._get(f"/api/artifacts/entity/{entity_id}", **params)

    def analyze_artifact(self, artifact_id: str, *, mode: str | None = None) -> dict:
        """Run or rerun hosted IRT on an artifact."""
        body: dict[str, Any] = {}
        if mode:
            body["mode"] = mode
        return self._post(f"/api/artifacts/{artifact_id}/analyze", body)

    def baselines(self, entity_id: str, *, year: int | None = None) -> dict:
        """List entity baselines, or fetch a specific yearly baseline."""
        if year is not None:
            return self._get(f"/api/baselines/entity/{entity_id}/{year}")
        return self._get(f"/api/baselines/entity/{entity_id}")

    # 5. ENTITY DETAIL
    def entity(self, entity_id: str) -> dict:
        """Get entity detail from timeline endpoint."""
        return self._get(f"/api/timeline/{entity_id}")

    # 6. PLATFORM
    def stats(self) -> Stats:
        """Get platform statistics."""
        data = self._get("/api/stats")
        return Stats.from_dict(data)

    def countries(self) -> list[dict]:
        """List all tracked countries."""
        data = self._get("/api/geo/countries")
        return data.get("countries", [])

    def states(self, country_id: str) -> list[dict]:
        """List states in a country."""
        data = self._get(f"/api/geo/states/{country_id}")
        return data.get("states", [])

    def cities(self, state_id: str) -> list[dict]:
        """List cities in a state."""
        data = self._get(f"/api/geo/cities/{state_id}")
        return data.get("cities", [])


# ---------------------------------------------------------------------------
# Async client — same API, non-blocking
# ---------------------------------------------------------------------------


class AsyncMAIF:
    """Async MyAIFingerprint client.

    Usage::

        import asyncio
        from myaifingerprint import AsyncMAIF

        async def main():
            async with AsyncMAIF("your-api-key") as client:
                result = await client.audit("Elon Musk")
                print(result.consensus.identity)

        asyncio.run(main())
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: int = _TIMEOUT,
    ):
        self.api_key = api_key or os.environ.get("MAIF_API_KEY", "")
        self.base_url = (base_url or os.environ.get("MAIF_BASE_URL", _DEFAULT_BASE)).rstrip("/")
        self._http = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=timeout,
            headers=self._headers(),
        )

    def _headers(self) -> dict:
        h = {"Accept": "application/json"}
        if self.api_key:
            h["X-API-Key"] = self.api_key
        return h

    async def close(self) -> None:
        await self._http.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self.close()

    async def _request(self, method: str, path: str, **kwargs) -> dict:
        resp = await self._http.request(method, path, **kwargs)
        return _handle_response(resp)

    async def _get(self, path: str, **params) -> dict:
        return await self._request("GET", path, params=params)

    async def _post(self, path: str, body: dict | None = None) -> dict:
        return await self._request("POST", path, json=body)

    # -- public API (mirrors sync client) -----------------------------------

    async def audit(self, entity: str, *, entity_type: str = "auto", city: str | None = None, email: str | None = None) -> AuditResult:
        """Run a full multi-model audit on any public entity."""
        body: dict[str, Any] = {"entity": entity, "entity_type": entity_type}
        if city:
            body["city"] = city
        if email:
            body["email"] = email
        data = await self._post("/api/run-single-audit", body)
        return AuditResult.from_dict(data)

    async def audit_raw(self, entity: str, *, entity_type: str = "auto", city: str | None = None) -> dict:
        """Run audit and return raw snapshots (no consensus)."""
        body: dict[str, Any] = {"entity": entity, "entity_type": entity_type}
        if city:
            body["city"] = city
        return await self._post("/api/run-audit-only", body)

    async def consensus(self, entity_id: str, *, entity_name: str | None = None, snapshot_limit: int = 50) -> ConsensusResult:
        """Build consensus from existing snapshots."""
        body: dict[str, Any] = {"entity_id": entity_id, "snapshot_limit": snapshot_limit}
        if entity_name:
            body["entity_name"] = entity_name
        data = await self._post("/api/compute-consensus", body)
        return ConsensusResult.from_dict(data)

    async def browse(self, entity_type: str = "business", *, page: int = 1, per_page: int = 50, sort: str = "views") -> BrowseResult:
        """Browse the entity directory."""
        data = await self._get("/directory/api/browse", type=entity_type, page=page, per_page=per_page, sort=sort)
        return BrowseResult.from_dict(data)

    async def search(self, query: str, *, page: int = 1) -> BrowseResult:
        """Search entities by name."""
        data = await self._get("/directory/api/browse", q=query, page=page)
        return BrowseResult.from_dict(data)

    async def timeline(self, entity_id: str) -> list[TimelineEntry]:
        """Get the full audit timeline."""
        data = await self._get(f"/api/timeline/{entity_id}")
        return [TimelineEntry.from_dict(s) for s in data.get("snapshots", [])]

    async def mutations(self, entity_id: str) -> list[Mutation]:
        """Get perception mutations (drift)."""
        data = await self._get(f"/api/timeline/{entity_id}/mutations")
        return [Mutation.from_dict(m) for m in data.get("mutations", [])]

    async def diff(self, entity_id: str, old_snapshot: str, new_snapshot: str) -> dict:
        """Compare two snapshots."""
        return await self._get(f"/api/timeline/{entity_id}/diff", old=old_snapshot, new=new_snapshot)

    async def submit_artifact(
        self,
        entity_id: str,
        title: str,
        artifact_date: str,
        *,
        artifact_type: str = "document",
        content_text: str | None = None,
        source_url: str | None = None,
        author_name: str | None = None,
        operator_email: str | None = None,
        tags: list[str] | None = None,
        auto_analyze: bool = False,
    ) -> dict:
        """Submit a dated artifact to the hosted IRT engine."""
        body: dict[str, Any] = {
            "entity_id": entity_id,
            "title": title,
            "artifact_date": artifact_date,
            "artifact_type": artifact_type,
            "auto_analyze": auto_analyze,
        }
        if content_text:
            body["content_text"] = content_text
        if source_url:
            body["source_url"] = source_url
        if author_name:
            body["author_name"] = author_name
        if operator_email:
            body["operator_email"] = operator_email
        if tags:
            body["tags"] = tags
        return await self._post("/api/artifacts", body)

    async def artifact(self, artifact_id: str) -> dict:
        """Get a single artifact and its IRT analysis."""
        return await self._get(f"/api/artifacts/{artifact_id}")

    async def artifacts(self, entity_id: str, *, artifact_type: str | None = None, limit: int = 50) -> dict:
        """List artifacts for an entity."""
        params: dict[str, Any] = {"limit": limit}
        if artifact_type:
            params["type"] = artifact_type
        return await self._get(f"/api/artifacts/entity/{entity_id}", **params)

    async def analyze_artifact(self, artifact_id: str, *, mode: str | None = None) -> dict:
        """Run or rerun hosted IRT on an artifact."""
        body: dict[str, Any] = {}
        if mode:
            body["mode"] = mode
        return await self._post(f"/api/artifacts/{artifact_id}/analyze", body)

    async def baselines(self, entity_id: str, *, year: int | None = None) -> dict:
        """List entity baselines, or fetch a specific yearly baseline."""
        if year is not None:
            return await self._get(f"/api/baselines/entity/{entity_id}/{year}")
        return await self._get(f"/api/baselines/entity/{entity_id}")

    async def entity(self, entity_id: str) -> dict:
        """Get entity detail."""
        return await self._get(f"/api/timeline/{entity_id}")

    async def stats(self) -> Stats:
        """Platform stats."""
        data = await self._get("/api/stats")
        return Stats.from_dict(data)

    async def countries(self) -> list[dict]:
        """List countries."""
        data = await self._get("/api/geo/countries")
        return data.get("countries", [])

    async def states(self, country_id: str) -> list[dict]:
        """List states."""
        data = await self._get(f"/api/geo/states/{country_id}")
        return data.get("states", [])

    async def cities(self, state_id: str) -> list[dict]:
        """List cities."""
        data = await self._get(f"/api/geo/cities/{state_id}")
        return data.get("cities", [])


# ---------------------------------------------------------------------------
# Shared response handler
# ---------------------------------------------------------------------------

def _handle_response(resp: httpx.Response) -> dict:
    """Turn HTTP response into dict or raise the right exception."""
    if resp.status_code == 401:
        raise AuthenticationError(
            "Invalid API key. Get one at https://myaifingerprint.com/settings",
            status_code=401,
        )
    if resp.status_code == 429:
        retry = resp.headers.get("Retry-After")
        raise RateLimitError(
            "Rate limit exceeded. Upgrade at https://myaifingerprint.com/pricing",
            retry_after=int(retry) if retry else None,
            status_code=429,
        )
    if resp.status_code == 404:
        raise NotFoundError("Entity not found", status_code=404)

    try:
        data = resp.json()
    except Exception:
        raise MAIFError(f"Invalid response: {resp.text[:200]}", status_code=resp.status_code)

    if resp.status_code >= 400:
        msg = data.get("error", data.get("message", f"HTTP {resp.status_code}"))
        if "audit" in msg.lower():
            raise AuditError(msg, status_code=resp.status_code, response=data)
        raise MAIFError(msg, status_code=resp.status_code, response=data)

    return data
