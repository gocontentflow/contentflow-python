from __future__ import annotations

import click

from contentflow._version import __version__


@click.group()
@click.version_option(__version__, prog_name="contentflow")
@click.option("--api-key", envvar="CONTENTFLOW_API_KEY", help="API key (or set CONTENTFLOW_API_KEY).")
@click.option("--base-url", default=None, help="Override API base URL.")
@click.pass_context
def app(ctx: click.Context, api_key: str | None, base_url: str | None) -> None:
    """ContentFlow — Podcast Intelligence CLI."""
    ctx.ensure_object(dict)
    ctx.obj["api_key"] = api_key
    ctx.obj["base_url"] = base_url


def _get_client(ctx: click.Context):  # type: ignore[no-untyped-def]
    """Build a ContentFlow client from CLI context."""
    from contentflow import ContentFlow

    kwargs: dict = {}
    if ctx.obj.get("api_key"):
        kwargs["api_key"] = ctx.obj["api_key"]
    if ctx.obj.get("base_url"):
        kwargs["base_url"] = ctx.obj["base_url"]
    return ContentFlow(**kwargs)


from contentflow.cli._commands import jobs, search  # noqa: E402

app.add_command(jobs.group, "jobs")
app.add_command(search.group, "search")
