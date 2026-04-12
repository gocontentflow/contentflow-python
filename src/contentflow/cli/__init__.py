def cli() -> None:
    """ContentFlow CLI entrypoint."""
    try:
        from contentflow.cli._main import app

        app()
    except ImportError:
        import sys

        print(
            "CLI dependencies not installed. Install with:\n\n"
            "  pip install contentflow-sdk[cli]\n",
            file=sys.stderr,
        )
        sys.exit(1)
