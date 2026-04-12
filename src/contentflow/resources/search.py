from __future__ import annotations

from contentflow.resources._base import AsyncResource, SyncResource
from contentflow.types.search import HybridSearchResponse, SemanticSearchResponse


class Search(SyncResource):
    """Search across podcast content."""

    def hybrid(
        self,
        query: str,
        *,
        limit: int = 20,
        alpha: float = 0.5,
        speaker_ids: str | None = None,
        entity_ids: str | None = None,
        topic_ids: str | None = None,
        channel_ids: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> HybridSearchResponse:
        """Hybrid keyword + semantic search with RRF ranking.

        Args:
            query: Search query (e.g. ``"AI fundraising strategies"``).
            limit: Maximum results (1-100, default 20).
            alpha: Balance between keyword (0.0) and semantic (1.0). Default 0.5.
            speaker_ids: Comma-separated canonical speaker IDs to filter by.
            entity_ids: Comma-separated entity IDs to filter by.
            topic_ids: Comma-separated topic IDs to filter by.
            channel_ids: Comma-separated channel IDs to filter by.
            date_from: Filter from date (ISO format, e.g. ``"2024-01-01"``).
            date_to: Filter to date (ISO format).
        """
        return self._get(
            "/search",
            params={
                "query": query,
                "limit": limit,
                "alpha": alpha,
                "speaker_ids": speaker_ids,
                "entity_ids": entity_ids,
                "topic_ids": topic_ids,
                "channel_ids": channel_ids,
                "date_from": date_from,
                "date_to": date_to,
            },
            response_model=HybridSearchResponse,
        )

    def semantic(
        self,
        query: str,
        *,
        limit: int = 20,
        min_similarity: float = 0.3,
    ) -> SemanticSearchResponse:
        """Pure semantic search using embeddings with reranking.

        Args:
            query: Conceptual search query (e.g. ``"how to handle investor objections"``).
            limit: Maximum results (1-100, default 20).
            min_similarity: Minimum cosine similarity threshold (0.0-1.0, default 0.3).
        """
        return self._get(
            "/search/semantic",
            params={
                "query": query,
                "limit": limit,
                "min_similarity": min_similarity,
            },
            response_model=SemanticSearchResponse,
        )


class AsyncSearch(AsyncResource):
    """Search across podcast content (async)."""

    async def hybrid(
        self,
        query: str,
        *,
        limit: int = 20,
        alpha: float = 0.5,
        speaker_ids: str | None = None,
        entity_ids: str | None = None,
        topic_ids: str | None = None,
        channel_ids: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> HybridSearchResponse:
        """Hybrid keyword + semantic search with RRF ranking."""
        return await self._get(
            "/search",
            params={
                "query": query,
                "limit": limit,
                "alpha": alpha,
                "speaker_ids": speaker_ids,
                "entity_ids": entity_ids,
                "topic_ids": topic_ids,
                "channel_ids": channel_ids,
                "date_from": date_from,
                "date_to": date_to,
            },
            response_model=HybridSearchResponse,
        )

    async def semantic(
        self,
        query: str,
        *,
        limit: int = 20,
        min_similarity: float = 0.3,
    ) -> SemanticSearchResponse:
        """Pure semantic search using embeddings with reranking."""
        return await self._get(
            "/search/semantic",
            params={
                "query": query,
                "limit": limit,
                "min_similarity": min_similarity,
            },
            response_model=SemanticSearchResponse,
        )
