from __future__ import annotations

import json

import click


@click.group("search")
def group() -> None:
    """Search across podcast content."""


@group.command("hybrid")
@click.argument("query")
@click.option("--limit", default=20, help="Max results (1-100).")
@click.option("--alpha", default=0.5, help="Keyword (0.0) vs semantic (1.0) balance.")
@click.option("--speaker-ids", default=None, help="Comma-separated speaker IDs.")
@click.option("--entity-ids", default=None, help="Comma-separated entity IDs.")
@click.option("--topic-ids", default=None, help="Comma-separated topic IDs.")
@click.option("--channel-ids", default=None, help="Comma-separated channel IDs.")
@click.option("--date-from", default=None, help="From date (ISO format).")
@click.option("--date-to", default=None, help="To date (ISO format).")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def hybrid(
    ctx: click.Context,
    query: str,
    limit: int,
    alpha: float,
    speaker_ids: str | None,
    entity_ids: str | None,
    topic_ids: str | None,
    channel_ids: str | None,
    date_from: str | None,
    date_to: str | None,
    as_json: bool,
) -> None:
    """Hybrid keyword + semantic search."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.search.hybrid(
        query,
        limit=limit,
        alpha=alpha,
        speaker_ids=speaker_ids,
        entity_ids=entity_ids,
        topic_ids=topic_ids,
        channel_ids=channel_ids,
        date_from=date_from,
        date_to=date_to,
    )

    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        click.echo(f"Found {result.found} results in {result.search_time_ms}ms\n")
        for r in result.results:
            click.echo(f"  [{r.rrf_score:.3f}] {r.title or r.job_id}")
            click.echo(f"           {r.best_chunk_text[:120]}...")
            click.echo()


@group.command("semantic")
@click.argument("query")
@click.option("--limit", default=20, help="Max results (1-100).")
@click.option("--min-similarity", default=0.3, help="Minimum similarity (0.0-1.0).")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def semantic(ctx: click.Context, query: str, limit: int, min_similarity: float, as_json: bool) -> None:
    """Pure semantic search."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.search.semantic(query, limit=limit, min_similarity=min_similarity)

    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        click.echo(f"Found {result.found} results (reranked: {result.reranked})\n")
        for r in result.results:
            click.echo(f"  [{r.score:.3f}] {r.title or r.job_id}")
            click.echo(f"           {r.best_chunk_text[:120]}...")
            click.echo()
