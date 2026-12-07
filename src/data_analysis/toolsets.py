"""Logical toolset definitions and selective registration helpers.

Allows clients to expose a focused subset of tools (via ``--toolsets`` or
``MCP_TOOLSETS``) to cut schema token overhead while keeping all 60 tools
registered by default.
"""
from __future__ import annotations

import json
import math
from collections.abc import Iterable
from typing import Any

TOOLSET_MODULES: dict[str, tuple[str, ...]] = {
    "core": ("exploration", "results", "style"),
    "preprocessing": ("preprocessing", "feature_engineering"),
    "viz": ("visualization", "distribution", "composition", "auto_viz"),
    "stats": ("statistics",),
    "ml": ("ml",),
}

_MODULE_TO_TOOLSET: dict[str, str] = {
    module: toolset
    for toolset, modules in TOOLSET_MODULES.items()
    for module in modules
}


def _default_mcp():
    from . import tools  # noqa: F401  (registers all @mcp.tool functions)
    from .server import mcp

    return mcp


def _tool_module_name(tool: Any) -> str:
    return tool.fn.__module__.rsplit(".", 1)[-1]


def _validate_toolset_names(names: Iterable[str]) -> tuple[str, ...]:
    valid = ", ".join([*TOOLSET_MODULES, "all"])
    normalized: list[str] = []
    for raw in names:
        name = raw.strip().lower()
        if not name:
            continue
        if name != "all" and name not in TOOLSET_MODULES:
            raise ValueError(f"Unknown toolset {raw!r}. Valid choices: {valid}.")
        normalized.append(name)
    return tuple(dict.fromkeys(normalized))


def _resolve_allowed_modules(toolsets: Iterable[str] | None) -> set[str] | None:
    if toolsets is None:
        return None
    validated = _validate_toolset_names(toolsets)
    if "all" in validated:
        return None
    return {
        module
        for ts in validated
        for module in TOOLSET_MODULES[ts]
    }


def parse_toolsets(spec: str | None) -> tuple[str, ...] | None:
    """Parse a comma-separated toolset string; returns ``None`` for all tools."""
    if spec is None:
        return None
    parts = [part for part in spec.split(",") if part.strip()]
    if not parts:
        return None
    validated = _validate_toolset_names(parts)
    if "all" in validated:
        return None
    return validated


def get_toolset_for_module(module_name: str) -> str:
    """Return the logical toolset name owning ``module_name``."""
    short_name = module_name.rsplit(".", 1)[-1]
    if short_name not in _MODULE_TO_TOOLSET:
        raise ValueError(f"Unknown tool module {module_name!r}.")
    return _MODULE_TO_TOOLSET[short_name]


def get_tool_module_map(mcp_instance: Any = None) -> dict[str, str]:
    """Return a sorted ``{tool_name: module_name}`` mapping for registered tools."""
    server = mcp_instance if mcp_instance is not None else _default_mcp()
    tools = sorted(server._tool_manager.list_tools(), key=lambda t: t.name)
    return {tool.name: _tool_module_name(tool) for tool in tools}


def filter_mcp_tools(mcp_instance: Any, toolsets: Iterable[str] | None) -> list[str]:
    """Remove tools outside ``toolsets`` from ``mcp_instance`` and return active names."""
    allowed_modules = _resolve_allowed_modules(toolsets)
    if allowed_modules is not None:
        for tool in list(mcp_instance._tool_manager.list_tools()):
            if _tool_module_name(tool) not in allowed_modules:
                mcp_instance.remove_tool(tool.name)
    return sorted(t.name for t in mcp_instance._tool_manager.list_tools())


def get_tool_catalog(
    toolsets: Iterable[str] | None = None,
    mcp_instance: Any = None,
) -> list[dict[str, Any]]:
    """Return metadata and estimated schema token counts for matching tools."""
    allowed_modules = _resolve_allowed_modules(toolsets)
    server = mcp_instance if mcp_instance is not None else _default_mcp()
    catalog: list[dict[str, Any]] = []
    for tool in sorted(server._tool_manager.list_tools(), key=lambda t: t.name):
        module = _tool_module_name(tool)
        if allowed_modules is not None and module not in allowed_modules:
            continue
        schema = dict(tool.parameters or {})
        schema_json = json.dumps(schema, sort_keys=True)
        catalog.append(
            {
                "name": tool.name,
                "toolset": get_toolset_for_module(module),
                "module": module,
                "description": (tool.description or "").strip(),
                "input_schema": schema,
                "estimated_schema_tokens": math.ceil(len(schema_json) / 4),
            }
        )
    return catalog
