# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-04-13

### Added

- Initial release of the ContentFlow Python SDK
- `ContentFlow` (sync) and `AsyncContentFlow` (async) clients using `httpx`
- Jobs resource: `create`, `get`, `wait`, `create_and_wait`, `get_transcript`,
  `get_summary`, `get_speakers`, `get_segments`, `get_entities`, `get_topics`
- Search resource: `hybrid` (keyword + semantic with filters), `semantic`
- CLI tool: `contentflow jobs ...`, `contentflow search ...`
  (via `pip install contentflow-sdk[cli]`)
- Typed Pydantic v2 response models with IDE autocomplete
- Automatic retries with exponential backoff on 429 and 5xx responses
- Smart job polling with `jobs.wait()` — exponential backoff, timeout handling
- `RateLimitError` parses `X-RateLimit-*` headers into attributes
- Full exception hierarchy: `ContentFlowError` → `APIError` → `APIStatusError`
  with status-code subclasses
- Python 3.9 through 3.13 support
- PEP 561 typing marker (`py.typed`)

[0.1.0]: https://github.com/gocontentflow/contentflow-python/releases/tag/v0.1.0
