"""Install Orquestator MultiAgents in a development project."""

import argparse
from pathlib import Path

from .bundles._version import __version__
from .bundles.rendering import ADAPTERS, render_installation
from .installer.project import install_project


def main():
    parser = argparse.ArgumentParser(prog="orquestator", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(required=True)
    init = commands.add_parser(
        "init", help="Install or update the selected harness integration."
    )
    init.add_argument("--harness", required=True, choices=ADAPTERS)
    init.add_argument(
        "--target",
        type=Path,
        default=Path.cwd(),
        help="Existing project directory (default: current directory).",
    )
    init.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the changes without writing project files.",
    )
    args = parser.parse_args()

    try:
        payload, startup = render_installation(args.harness)
        install_project(
            args.target,
            args.harness,
            payload,
            startup,
            version=__version__,
            apply=not args.dry_run,
        )
        if not args.dry_run:
            print(ADAPTERS[args.harness]["start"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Installation stopped: {error}\n")


if __name__ == "__main__":
    main()
