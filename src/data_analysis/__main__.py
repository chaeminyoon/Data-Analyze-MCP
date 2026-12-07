"""Entry point: ``python -m data_analysis`` starts the MCP server over stdio."""
from __future__ import annotations

import argparse
import os
from collections.abc import Sequence

from . import prompts  # noqa: F401  (registers the default prompt)
from . import tools  # noqa: F401  (registers all @mcp.tool functions)
from .server import mcp
from .toolsets import TOOLSET_MODULES, filter_mcp_tools, parse_toolsets


def _build_parser() -> argparse.ArgumentParser:
    choices = ", ".join([*TOOLSET_MODULES, "all"])
    parser = argparse.ArgumentParser(
        prog="data-analysis",
        description="Start the Data-Analyze-MCP stdio server.",
    )
    parser.add_argument(
        "--toolsets",
        default=None,
        help=(
            "Comma-separated toolsets to expose "
            f"({choices}). Defaults to MCP_TOOLSETS env var or all 60 tools."
        ),
    )
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="Print active tool names for the selected toolsets and exit.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    """Parse CLI/env toolset options, filter tools if requested, and run server."""
    args = _build_parser().parse_args(argv)
    spec = args.toolsets if args.toolsets is not None else os.getenv("MCP_TOOLSETS")
    selected = parse_toolsets(spec)
    active = filter_mcp_tools(mcp, selected)
    if args.list_tools:
        for name in active:
            print(name)
        return
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
