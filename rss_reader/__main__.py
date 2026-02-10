import sys


def main() -> None:
    """Main entry point with subcommands."""
    if len(sys.argv) > 1 and sys.argv[1] == "save":
        # Remove 'save' from args and pass to save_cli
        sys.argv.pop(1)
        from .save_cli import main as save_main
        save_main()
    elif len(sys.argv) > 1 and sys.argv[1] == "push":
        # Remove 'push' from args and pass to push_cli
        sys.argv.pop(1)
        from .push_cli import main as push_main
        push_main()
    elif len(sys.argv) > 1 and sys.argv[1] == "pipeline":
        # Remove 'pipeline' from args and pass to pipeline
        sys.argv.pop(1)
        from .pipeline import main as pipeline_main
        pipeline_main()
    else:
        from .cli import main as cli_main
        cli_main()


if __name__ == "__main__":
    main()
