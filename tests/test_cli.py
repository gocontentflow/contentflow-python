from __future__ import annotations

import json

import httpx
import respx
from click.testing import CliRunner

from contentflow.cli._main import app
from tests.conftest import load_fixture

BASE = "https://api.gocontentflow.com/api/external/v1"


class TestCLIJobs:
    @respx.mock
    def test_create(self) -> None:
        pending = load_fixture("job_pending.json")
        respx.post(f"{BASE}/jobs").mock(return_value=httpx.Response(201, json=pending))

        runner = CliRunner()
        result = runner.invoke(app, ["--api-key", "pk_test_123", "jobs", "create", "https://youtube.com/watch?v=test"])
        assert result.exit_code == 0
        assert "job-abc123" in result.output

    @respx.mock
    def test_get(self) -> None:
        completed = load_fixture("job_completed.json")
        respx.get(f"{BASE}/jobs/job-abc123").mock(return_value=httpx.Response(200, json=completed))

        runner = CliRunner()
        result = runner.invoke(app, ["--api-key", "pk_test_123", "jobs", "get", "job-abc123"])
        assert result.exit_code == 0
        assert "COMPLETED" in result.output

    @respx.mock
    def test_get_json_output(self) -> None:
        completed = load_fixture("job_completed.json")
        respx.get(f"{BASE}/jobs/job-abc123").mock(return_value=httpx.Response(200, json=completed))

        runner = CliRunner()
        result = runner.invoke(app, ["--api-key", "pk_test_123", "jobs", "get", "job-abc123", "--json-output"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert parsed["id"] == "job-abc123"


class TestCLISearch:
    @respx.mock
    def test_hybrid(self) -> None:
        data = load_fixture("search_hybrid.json")
        respx.get(f"{BASE}/search").mock(return_value=httpx.Response(200, json=data))

        runner = CliRunner()
        result = runner.invoke(app, ["--api-key", "pk_test_123", "search", "hybrid", "AI fundraising"])
        assert result.exit_code == 0
        assert "2 results" in result.output

    @respx.mock
    def test_semantic(self) -> None:
        data = load_fixture("search_semantic.json")
        respx.get(f"{BASE}/search/semantic").mock(return_value=httpx.Response(200, json=data))

        runner = CliRunner()
        result = runner.invoke(app, ["--api-key", "pk_test_123", "search", "semantic", "investor objections"])
        assert result.exit_code == 0
        assert "1 results" in result.output


class TestCLIVersion:
    def test_version(self) -> None:
        runner = CliRunner()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output
