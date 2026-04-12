from __future__ import annotations

import pytest

from contentflow import AsyncContentFlow, ContentFlow, ContentFlowError


class TestContentFlowInit:
    def test_requires_api_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("CONTENTFLOW_API_KEY", raising=False)
        with pytest.raises(ContentFlowError, match="API key is required"):
            ContentFlow()

    def test_api_key_from_param(self) -> None:
        client = ContentFlow(api_key="pk_test_123")
        assert client.api_key == "pk_test_123"
        client.close()

    def test_api_key_from_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("CONTENTFLOW_API_KEY", "pk_test_env")
        client = ContentFlow()
        assert client.api_key == "pk_test_env"
        client.close()

    def test_param_overrides_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("CONTENTFLOW_API_KEY", "pk_test_env")
        client = ContentFlow(api_key="pk_test_param")
        assert client.api_key == "pk_test_param"
        client.close()

    def test_default_base_url(self) -> None:
        client = ContentFlow(api_key="pk_test_123")
        assert client.base_url == "https://api.gocontentflow.com"
        client.close()

    def test_custom_base_url(self) -> None:
        client = ContentFlow(api_key="pk_test_123", base_url="http://localhost:8000")
        assert client.base_url == "http://localhost:8000"
        client.close()

    def test_trailing_slash_stripped(self) -> None:
        client = ContentFlow(api_key="pk_test_123", base_url="http://localhost:8000/")
        assert client.base_url == "http://localhost:8000"
        client.close()

    def test_context_manager(self) -> None:
        with ContentFlow(api_key="pk_test_123") as client:
            assert client.api_key == "pk_test_123"

    def test_has_resources(self) -> None:
        client = ContentFlow(api_key="pk_test_123")
        assert hasattr(client, "jobs")
        assert hasattr(client, "search")
        client.close()

    def test_user_agent(self) -> None:
        client = ContentFlow(api_key="pk_test_123")
        assert client._user_agent.startswith("contentflow-python/")
        client.close()


class TestAsyncContentFlowInit:
    def test_requires_api_key(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("CONTENTFLOW_API_KEY", raising=False)
        with pytest.raises(ContentFlowError, match="API key is required"):
            AsyncContentFlow()

    def test_api_key_from_param(self) -> None:
        client = AsyncContentFlow(api_key="pk_test_123")
        assert client.api_key == "pk_test_123"

    def test_has_resources(self) -> None:
        client = AsyncContentFlow(api_key="pk_test_123")
        assert hasattr(client, "jobs")
        assert hasattr(client, "search")
