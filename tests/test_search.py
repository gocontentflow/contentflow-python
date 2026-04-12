from __future__ import annotations

import httpx
import pytest
import respx

from contentflow import ContentFlow
from contentflow.types import HybridSearchResponse, SemanticSearchResponse

BASE = "https://api.gocontentflow.com/api/external/v1"


@pytest.fixture()
def client() -> ContentFlow:
    return ContentFlow(api_key="pk_test_123")


class TestHybridSearch:
    @respx.mock
    def test_basic(self, client: ContentFlow, search_hybrid_json: dict) -> None:
        respx.get(f"{BASE}/search").mock(return_value=httpx.Response(200, json=search_hybrid_json))
        result = client.search.hybrid("AI fundraising")
        assert isinstance(result, HybridSearchResponse)
        assert result.found == 2
        assert len(result.results) == 1
        assert result.results[0].rrf_score == 0.95

    @respx.mock
    def test_with_filters(self, client: ContentFlow, search_hybrid_json: dict) -> None:
        route = respx.get(f"{BASE}/search").mock(
            return_value=httpx.Response(200, json=search_hybrid_json)
        )
        client.search.hybrid(
            "AI fundraising",
            limit=10,
            alpha=0.7,
            topic_ids="top-001",
            date_from="2024-01-01",
        )
        assert route.called
        request = route.calls[0].request
        assert "limit=10" in str(request.url)
        assert "alpha=0.7" in str(request.url)


class TestSemanticSearch:
    @respx.mock
    def test_basic(self, client: ContentFlow, search_semantic_json: dict) -> None:
        respx.get(f"{BASE}/search/semantic").mock(
            return_value=httpx.Response(200, json=search_semantic_json)
        )
        result = client.search.semantic("investor objections")
        assert isinstance(result, SemanticSearchResponse)
        assert result.reranked is True
        assert result.results[0].best_chunk_speaker == "Bob Smith"
