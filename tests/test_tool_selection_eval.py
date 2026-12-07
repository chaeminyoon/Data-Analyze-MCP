"""Tests for toolset filtering, CLI entry point, and 30-query tool-selection eval."""
from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest
from mcp.server.fastmcp import FastMCP

from benchmarks.tool_selection_eval import DEFAULT_CASES_PATH, load_cases, run_llm_eval, run_offline_eval
from data_analysis import tools  # noqa: F401
from data_analysis.server import mcp
from data_analysis.toolsets import (
    TOOLSET_MODULES,
    filter_mcp_tools,
    get_tool_catalog,
    get_tool_module_map,
    get_toolset_for_module,
    parse_toolsets,
)


def _clone_fastmcp() -> FastMCP:
    clone = FastMCP("TestSubset")
    for tool in mcp._tool_manager.list_tools():
        clone.add_tool(tool.fn, name=tool.name, description=tool.description)
    return clone


def test_parse_toolsets_valid_and_invalid():
    assert parse_toolsets(None) is None
    assert parse_toolsets("") is None
    assert parse_toolsets("   ") is None
    assert parse_toolsets("all") is None
    assert parse_toolsets("core, all") is None
    assert parse_toolsets("core") == ("core",)
    assert parse_toolsets(" CORE , ml , core ") == ("core", "ml")

    with pytest.raises(ValueError, match="Unknown toolset"):
        parse_toolsets("core,nonexistent")


def test_toolset_modules_cover_all_60_tools():
    module_map = get_tool_module_map()
    assert len(module_map) == 60
    all_modules = {m for mods in TOOLSET_MODULES.values() for m in mods}
    assert len(all_modules) == 11
    assert set(module_map.values()) == all_modules
    for mod in all_modules:
        assert get_toolset_for_module(mod) in TOOLSET_MODULES


def test_filter_mcp_tools_on_cloned_instance_leaves_global_intact():
    clone = _clone_fastmcp()
    assert len(filter_mcp_tools(clone, None)) == 60

    active = filter_mcp_tools(clone, ("core", "stats"))
    assert len(active) == 16
    assert "profile_dataset" in active
    assert "test_ttest" in active
    assert "compare_models" not in active

    # Global server instance must remain untouched for other tests.
    assert len(asyncio.run(mcp.list_tools())) == 60


def test_cli_list_tools_subprocess():
    proc = subprocess.run(
        [sys.executable, "-m", "data_analysis", "--toolsets", "core,ml", "--list-tools"],
        capture_output=True,
        text=True,
        check=True,
    )
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    assert len(lines) == 18
    assert "profile_dataset" in lines
    assert "compare_models" in lines
    assert "plot_histogram" not in lines


def test_eval_cases_coverage_and_schema_validity():
    cases = load_cases(DEFAULT_CASES_PATH)
    assert len(cases) == 30

    registered = {t.name for t in asyncio.run(mcp.list_tools())}
    module_map = get_tool_module_map()
    all_modules = {m for mods in TOOLSET_MODULES.values() for m in mods}

    seen_ids: set[str] = set()
    seen_modules: set[str] = set()
    seen_toolsets: set[str] = set()

    for case in cases:
        assert case["id"] not in seen_ids
        seen_ids.add(case["id"])

        expected = case["expected_tool"]
        assert expected in registered
        assert expected in case["acceptable_tools"]
        for alt in case["acceptable_tools"]:
            assert alt in registered

        assert module_map[expected] == case["module"]
        assert get_toolset_for_module(case["module"]) == case["toolset"]
        seen_modules.add(case["module"])
        seen_toolsets.add(case["toolset"])

    assert seen_modules == all_modules
    assert seen_toolsets == set(TOOLSET_MODULES)


def test_offline_eval_metrics_and_outputs(tmp_path: Path):
    full_catalog = get_tool_catalog()
    assert len(full_catalog) == 60
    assert all(item["estimated_schema_tokens"] > 0 for item in full_catalog)

    results = run_offline_eval(out_dir=tmp_path)
    assert results["mode"] == "offline"
    assert results["num_cases"] == 30

    full = results["full_catalog"]
    scoped = results["scoped_catalog"]
    assert full["mean_exposed_tools"] == 60.0
    assert scoped["mean_exposed_tools"] < 30.0
    assert results["token_reduction_pct"] > 50.0

    for regime in (full, scoped):
        assert 0.0 <= regime["top1_accuracy"] <= 1.0
        assert 0.0 <= regime["top3_accuracy"] <= 1.0
        assert 0.0 <= regime["mrr"] <= 1.0
        assert regime["top3_accuracy"] >= regime["top1_accuracy"]

    json_file = tmp_path / "tool_selection_results.json"
    md_file = tmp_path / "tool_selection_results.md"
    assert json_file.exists()
    assert md_file.exists()
    parsed = json.loads(json_file.read_text(encoding="utf-8"))
    assert parsed["num_cases"] == 30


def test_llm_eval_requires_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        run_llm_eval()
