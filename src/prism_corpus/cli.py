"""Command-line entry point for prism-corpus."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from prism_corpus import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prism",
        description=(
            "PRISM (Procedural Research Inventory for Synthetic Messaging): "
            "deterministic, defanged synthetic message and benign-twin generator."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser(
        "generate",
        help="Synthesise messages and matched benign twins from structural blueprints (planned).",
    )
    subparsers.add_parser(
        "validate",
        help="Validate blueprints or corpora against schemas and RFC 2606 rules (planned).",
    )
    subparsers.add_parser(
        "export",
        help="Export corpora to JSONL, CSV, or MsgVerify mock bundles (planned).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    raise NotImplementedError(f"Subcommand '{args.command}' is not implemented yet.")


if __name__ == "__main__":
    raise SystemExit(main())
