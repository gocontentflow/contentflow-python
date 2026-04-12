from __future__ import annotations

import json

import click


@click.group("jobs")
def group() -> None:
    """Manage transcription jobs."""


@group.command("create")
@click.argument("youtube_url")
@click.option("--email", default=None, help="Notification email.")
@click.option("--wait", "wait_for", is_flag=True, help="Wait for job to complete.")
@click.option("--timeout", default=600.0, help="Max seconds to wait (with --wait).")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def create(
    ctx: click.Context, youtube_url: str, email: str | None, wait_for: bool, timeout: float, as_json: bool
) -> None:
    """Submit a YouTube video for transcription."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    job = client.jobs.create(youtube_url=youtube_url, email=email)

    if wait_for:
        _print_status(job, as_json, prefix="Submitted")
        if not as_json:
            click.echo("Waiting for completion...")
        job = client.jobs.wait(job.id, timeout=timeout)

    _print_status(job, as_json)


@group.command("get")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def get(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get job status and details."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    job = client.jobs.get(job_id)
    _print_status(job, as_json)


@group.command("wait")
@click.argument("job_id")
@click.option("--timeout", default=600.0, help="Max seconds to wait.")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def wait(ctx: click.Context, job_id: str, timeout: float, as_json: bool) -> None:
    """Wait for a job to complete."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    if not as_json:
        click.echo(f"Waiting for job {job_id}...")
    job = client.jobs.wait(job_id, timeout=timeout)
    _print_status(job, as_json)


@group.command("transcript")
@click.argument("job_id")
@click.option("--format", "fmt", default="json", type=click.Choice(["json", "srt", "markdown", "plain"]))
@click.option("--output", "-o", default=None, help="Output file (default: stdout).")
@click.pass_context
def transcript(ctx: click.Context, job_id: str, fmt: str, output: str | None) -> None:
    """Download transcript for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_transcript(job_id, format=fmt)

    text = json.dumps(result.model_dump(), indent=2) if fmt == "json" else result  # type: ignore[assignment]

    if output:
        with open(output, "w") as f:
            f.write(text)
        click.echo(f"Written to {output}")
    else:
        click.echo(text)


@group.command("summary")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def summary(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get AI summary for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_summary(job_id)
    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        for s in result.summaries:
            click.echo(f"[{s.prompt_type}] ({len(s.citations)} citations)\n")
            click.echo(s.content)
            click.echo()


@group.command("speakers")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def speakers(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get identified speakers for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_speakers(job_id)
    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        for s in result.speakers:
            parts = [s.speaker_name or s.speaker_id]
            if s.role_in_content:
                parts.append(f"({s.role_in_content})")
            if s.company_org:
                parts.append(f"@ {s.company_org}")
            if s.is_host:
                parts.append("[host]")
            click.echo("  ".join(parts))


@group.command("entities")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def entities(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get extracted entities for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_entities(job_id)
    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        for e in result.entities:
            count = f" (x{e.mention_count})" if e.mention_count and e.mention_count > 1 else ""
            click.echo(f"  {e.canonical_name}{count}")


@group.command("topics")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def topics(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get topic classifications for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_topics(job_id)
    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        for t in result.topics:
            primary = " *" if t.is_primary else ""
            conf = f" ({t.confidence:.0%})" if t.confidence else ""
            click.echo(f"  {t.name}{conf}{primary}")


@group.command("segments")
@click.argument("job_id")
@click.option("--json-output", "as_json", is_flag=True, help="Output raw JSON.")
@click.pass_context
def segments(ctx: click.Context, job_id: str, as_json: bool) -> None:
    """Get video segments for a completed job."""
    from contentflow.cli._main import _get_client

    client = _get_client(ctx)
    result = client.jobs.get_segments(job_id)
    if as_json:
        click.echo(json.dumps(result.model_dump(), indent=2))
    else:
        for s in result.segments:
            ts = ""
            if s.start is not None and s.stop is not None:
                ts = f" [{_fmt_time(s.start)} - {_fmt_time(s.stop)}]"
            click.echo(f"  {s.title or s.id}{ts}")


def _print_status(job, as_json: bool, prefix: str = "") -> None:  # type: ignore[no-untyped-def]
    if as_json:
        click.echo(json.dumps(job.model_dump(), indent=2))
    else:
        label = f"{prefix}: " if prefix else ""
        click.echo(f"{label}Job {job.id}  status={job.status}  progress={job.progress or 0}%")


def _fmt_time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"
