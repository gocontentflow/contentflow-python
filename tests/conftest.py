from __future__ import annotations

import json
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> dict | list:
    """Load a JSON fixture by filename."""
    with open(FIXTURES_DIR / name) as f:
        return json.load(f)


@pytest.fixture()
def job_pending() -> dict:
    return load_fixture("job_pending.json")  # type: ignore[return-value]


@pytest.fixture()
def job_completed() -> dict:
    return load_fixture("job_completed.json")  # type: ignore[return-value]


@pytest.fixture()
def transcript_json() -> list:
    return load_fixture("transcript.json")  # type: ignore[return-value]


@pytest.fixture()
def summary_json() -> dict:
    return load_fixture("summary.json")  # type: ignore[return-value]


@pytest.fixture()
def speakers_json() -> dict:
    return load_fixture("speakers.json")  # type: ignore[return-value]


@pytest.fixture()
def segments_json() -> dict:
    return load_fixture("segments.json")  # type: ignore[return-value]


@pytest.fixture()
def entities_json() -> dict:
    return load_fixture("entities.json")  # type: ignore[return-value]


@pytest.fixture()
def topics_json() -> dict:
    return load_fixture("topics.json")  # type: ignore[return-value]


@pytest.fixture()
def search_hybrid_json() -> dict:
    return load_fixture("search_hybrid.json")  # type: ignore[return-value]


@pytest.fixture()
def search_semantic_json() -> dict:
    return load_fixture("search_semantic.json")  # type: ignore[return-value]
