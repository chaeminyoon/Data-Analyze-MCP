"""30-query tool-selection benchmark comparing Full 60-tool vs Toolset-scoped routing.

Default ``--mode offline`` uses a deterministic BM25 lexical scorer over each
tool's live FastMCP metadata (name, description, parameter names/descriptions).
Optional ``--mode llm`` evaluates real OpenAI function-calling against the same
catalogs when ``OPENAI_API_KEY`` is configured.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from data_analysis.toolsets import TOOLSET_MODULES, get_tool_catalog

DEFAULT_CASES_PATH = Path(__file__).resolve().parent / "tool_selection_cases.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "results"

_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "in",
        "into",
        "is",
        "it",
        "of",
        "on",
        "or",
        "our",
        "that",
        "the",
        "to",
        "use",
        "using",
        "with",
    }
)


def _tokenize(text: str) -> list[str]:
    raw_tokens = re.findall(r"[a-z0-9]+", text.lower().replace("_", " "))
    return [tok for tok in raw_tokens if tok not in _STOPWORDS and len(tok) > 1]


def _extract_param_text(input_schema: dict[str, Any]) -> str:
    props = input_schema.get("properties", {})
    parts: list[str] = []
    for param_name, spec in props.items():
        if param_name == "csv_path":
            continue
        parts.append(param_name)
        if isinstance(spec, dict):
            if spec.get("description"):
                parts.append(str(spec["description"]))
            if spec.get("title"):
                parts.append(str(spec["title"]))
    return " ".join(parts)


class _BM25Scorer:
    """Field-weighted BM25 scorer over FastMCP tool schemas."""

    def __init__(self, catalog: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        self.catalog = catalog
        self.k1 = k1
        self.b = b
        self.doc_tokens: list[Counter[str]] = []
        self.doc_lengths: list[float] = []
        df: Counter[str] = Counter()

        for tool in catalog:
            counts: Counter[str] = Counter()
            for tok in _tokenize(tool["name"]):
                counts[tok] += 3.0
            for tok in _tokenize(tool["description"]):
                counts[tok] += 1.5
            for tok in _tokenize(_extract_param_text(tool["input_schema"])):
                counts[tok] += 1.0
            self.doc_tokens.append(counts)
            doc_len = sum(counts.values())
            self.doc_lengths.append(doc_len)
            for tok in counts:
                df[tok] += 1

        self.n_docs = len(catalog)
        self.avgdl = (sum(self.doc_lengths) / self.n_docs) if self.n_docs else 1.0
        self.idf = {
            tok: math.log(1.0 + (self.n_docs - freq + 0.5) / (freq + 0.5))
            for tok, freq in df.items()
        }

    def rank(self, query: str) -> list[str]:
        q_tokens = _tokenize(query)
        scored: list[tuple[float, str]] = []
        for idx, tool in enumerate(self.catalog):
            tf_map = self.doc_tokens[idx]
            dl = self.doc_lengths[idx]
            score = 0.0
            for tok in q_tokens:
                tf = tf_map.get(tok, 0.0)
                if tf <= 0.0:
                    continue
                idf = self.idf.get(tok, 0.0)
                denom = tf + self.k1 * (1.0 - self.b + self.b * dl / self.avgdl)
                score += idf * (tf * (self.k1 + 1.0)) / denom
            scored.append((score, tool["name"]))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [name for _, name in scored]


def load_cases(cases_path: Path | str = DEFAULT_CASES_PATH) -> list[dict[str, Any]]:
    """Load tool-selection evaluation cases from JSON."""
    with open(cases_path, encoding="utf-8") as fh:
        return json.load(fh)


def _scoped_toolsets_for(case_toolset: str) -> tuple[str, ...]:
    if case_toolset == "core":
        return ("core",)
    return ("core", case_toolset)


def _aggregate_regime(records: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(records)
    if n == 0:
        return {
            "count": 0,
            "top1_accuracy": 0.0,
            "acceptable_top1_accuracy": 0.0,
            "top3_accuracy": 0.0,
            "mrr": 0.0,
            "mean_exposed_tools": 0.0,
            "mean_schema_tokens": 0.0,
            "misclassified_cases": [],
        }

    top1_hits = sum(1 for r in records if r["top1_hit"])
    acc_hits = sum(1 for r in records if r["acceptable_hit"])
    top3_hits = sum(1 for r in records if r["top3_hit"])
    mrr_sum = sum(r["reciprocal_rank"] for r in records)
    mean_tools = sum(r["exposed_tools"] for r in records) / n
    mean_tokens = sum(r["schema_tokens"] for r in records) / n
    misclassified = [
        {
            "id": r["id"],
            "query": r["query"],
            "toolset": r["toolset"],
            "module": r["module"],
            "expected_tool": r["expected_tool"],
            "predicted_tool": r["predicted_tool"],
            "top3": r["top3"],
            "acceptable_hit": r["acceptable_hit"],
        }
        for r in records
        if not r["top1_hit"]
    ]
    result: dict[str, Any] = {
        "count": n,
        "top1_accuracy": round(top1_hits / n, 4),
        "acceptable_top1_accuracy": round(acc_hits / n, 4),
        "top3_accuracy": round(top3_hits / n, 4),
        "mrr": round(mrr_sum / n, 4),
        "mean_exposed_tools": round(mean_tools, 2),
        "mean_schema_tokens": round(mean_tokens, 1),
        "misclassified_cases": misclassified,
    }
    if any("schema_valid" in r for r in records):
        valid_count = sum(1 for r in records if r.get("schema_valid"))
        result["schema_valid_rate"] = round(valid_count / n, 4)
    return result


def _summarize_results(
    mode: str,
    full_records: list[dict[str, Any]],
    scoped_records: list[dict[str, Any]],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    full_summary = _aggregate_regime(full_records)
    scoped_summary = _aggregate_regime(scoped_records)
    full_tokens = full_summary["mean_schema_tokens"]
    scoped_tokens = scoped_summary["mean_schema_tokens"]
    reduction_pct = (
        round((1.0 - scoped_tokens / full_tokens) * 100.0, 2) if full_tokens else 0.0
    )

    by_toolset_full: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_toolset_scoped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in full_records:
        by_toolset_full[rec["toolset"]].append(rec)
    for rec in scoped_records:
        by_toolset_scoped[rec["toolset"]].append(rec)

    per_toolset: dict[str, Any] = {}
    for ts in TOOLSET_MODULES:
        f_ts = _aggregate_regime(by_toolset_full[ts])
        s_ts = _aggregate_regime(by_toolset_scoped[ts])
        ts_red = (
            round((1.0 - s_ts["mean_schema_tokens"] / f_ts["mean_schema_tokens"]) * 100.0, 2)
            if f_ts["mean_schema_tokens"]
            else 0.0
        )
        per_toolset[ts] = {
            "count": f_ts["count"],
            "full": {k: v for k, v in f_ts.items() if k != "misclassified_cases"},
            "scoped": {k: v for k, v in s_ts.items() if k != "misclassified_cases"},
            "token_reduction_pct": ts_red,
        }

    summary: dict[str, Any] = {
        "mode": mode,
        "num_cases": len(full_records),
        "full_catalog": full_summary,
        "scoped_catalog": scoped_summary,
        "token_reduction_pct": reduction_pct,
        "per_toolset": per_toolset,
    }
    if extra:
        summary.update(extra)
    return summary


def _score_offline_case(
    case: dict[str, Any],
    catalog: list[dict[str, Any]],
    scorer: _BM25Scorer,
) -> dict[str, Any]:
    ranked = scorer.rank(case["query"])
    expected = case["expected_tool"]
    rank_idx = ranked.index(expected) + 1 if expected in ranked else None
    predicted = ranked[0] if ranked else ""
    return {
        "id": case["id"],
        "query": case["query"],
        "toolset": case["toolset"],
        "module": case["module"],
        "expected_tool": expected,
        "predicted_tool": predicted,
        "top3": ranked[:3],
        "top1_hit": predicted == expected,
        "acceptable_hit": predicted in case["acceptable_tools"],
        "top3_hit": expected in ranked[:3],
        "reciprocal_rank": (1.0 / rank_idx) if rank_idx else 0.0,
        "exposed_tools": len(catalog),
        "schema_tokens": sum(item["estimated_schema_tokens"] for item in catalog),
    }


def run_offline_eval(
    cases_path: Path | str = DEFAULT_CASES_PATH,
    out_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Run deterministic BM25 tool-selection evaluation against live FastMCP schemas."""
    cases = load_cases(cases_path)
    full_catalog = get_tool_catalog()
    full_scorer = _BM25Scorer(full_catalog)

    scoped_cache: dict[tuple[str, ...], tuple[list[dict[str, Any]], _BM25Scorer]] = {}
    full_records: list[dict[str, Any]] = []
    scoped_records: list[dict[str, Any]] = []

    for case in cases:
        full_records.append(_score_offline_case(case, full_catalog, full_scorer))
        key = _scoped_toolsets_for(case["toolset"])
        if key not in scoped_cache:
            cat = get_tool_catalog(key)
            scoped_cache[key] = (cat, _BM25Scorer(cat))
        scoped_cat, scoped_scorer = scoped_cache[key]
        scoped_records.append(_score_offline_case(case, scoped_cat, scoped_scorer))

    results = _summarize_results("offline", full_records, scoped_records)
    if out_dir is not None:
        write_results(results, Path(out_dir))
    return results


def _to_openai_tools(catalog: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": item["name"],
                "description": item["description"],
                "parameters": item["input_schema"],
            },
        }
        for item in catalog
    ]


def _score_llm_case(
    client: Any,
    model: str,
    case: dict[str, Any],
    catalog: list[dict[str, Any]],
    openai_tools: list[dict[str, Any]],
    schema_by_name: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    import jsonschema

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Select the single best data-analysis MCP tool for the user's request. "
                    "Use placeholder path 'dataset.csv' when no file path is named."
                ),
            },
            {"role": "user", "content": case["query"]},
        ],
        tools=openai_tools,
        tool_choice="required",
        temperature=0,
    )
    tool_calls = resp.choices[0].message.tool_calls or []
    predicted = tool_calls[0].function.name if tool_calls else ""
    raw_args = tool_calls[0].function.arguments if tool_calls else "{}"
    schema_valid = False
    if predicted in schema_by_name:
        try:
            parsed_args = json.loads(raw_args)
            jsonschema.validate(instance=parsed_args, schema=schema_by_name[predicted])
            schema_valid = True
        except Exception:
            schema_valid = False

    expected = case["expected_tool"]
    hit = predicted == expected
    return {
        "id": case["id"],
        "query": case["query"],
        "toolset": case["toolset"],
        "module": case["module"],
        "expected_tool": expected,
        "predicted_tool": predicted,
        "top3": [predicted] if predicted else [],
        "top1_hit": hit,
        "acceptable_hit": predicted in case["acceptable_tools"],
        "top3_hit": hit,
        "reciprocal_rank": 1.0 if hit else 0.0,
        "schema_valid": schema_valid,
        "exposed_tools": len(catalog),
        "schema_tokens": sum(item["estimated_schema_tokens"] for item in catalog),
    }


def run_llm_eval(
    cases_path: Path | str = DEFAULT_CASES_PATH,
    out_dir: Path | str | None = None,
    model: str | None = None,
) -> dict[str, Any]:
    """Run live OpenAI function-calling evaluation (requires ``OPENAI_API_KEY``)."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY environment variable is required for --mode llm."
        )
    from openai import OpenAI

    chosen_model = model or os.getenv("MODEL_NAME", "gpt-4o-mini")
    client = OpenAI(api_key=api_key)
    cases = load_cases(cases_path)

    full_catalog = get_tool_catalog()
    full_openai = _to_openai_tools(full_catalog)
    full_schemas = {t["name"]: t["input_schema"] for t in full_catalog}

    scoped_cache: dict[
        tuple[str, ...],
        tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, dict[str, Any]]],
    ] = {}
    full_records: list[dict[str, Any]] = []
    scoped_records: list[dict[str, Any]] = []

    for case in cases:
        full_records.append(
            _score_llm_case(client, chosen_model, case, full_catalog, full_openai, full_schemas)
        )
        key = _scoped_toolsets_for(case["toolset"])
        if key not in scoped_cache:
            cat = get_tool_catalog(key)
            scoped_cache[key] = (
                cat,
                _to_openai_tools(cat),
                {t["name"]: t["input_schema"] for t in cat},
            )
        s_cat, s_openai, s_schemas = scoped_cache[key]
        scoped_records.append(
            _score_llm_case(client, chosen_model, case, s_cat, s_openai, s_schemas)
        )

    results = _summarize_results(
        "llm", full_records, scoped_records, extra={"model": chosen_model}
    )
    if out_dir is not None:
        write_results(results, Path(out_dir))
    return results


def format_markdown_report(results: dict[str, Any]) -> str:
    """Format benchmark summary into a concise Markdown report."""
    full = results["full_catalog"]
    scoped = results["scoped_catalog"]
    lines = [
        f"# Tool Selection Benchmark ({results['mode']} mode, {results['num_cases']} queries)",
        "",
        "| Regime | Top-1 Accuracy | Acceptable Top-1 | Top-3 Accuracy | MRR | Mean Exposed Tools | Mean Schema Tokens |",
        "|---|---:|---:|---:|---:|---:|---:|",
        (
            f"| Full (60 tools) | {full['top1_accuracy'] * 100:.1f}% "
            f"| {full['acceptable_top1_accuracy'] * 100:.1f}% "
            f"| {full['top3_accuracy'] * 100:.1f}% "
            f"| {full['mrr']:.3f} "
            f"| {full['mean_exposed_tools']:.1f} "
            f"| {full['mean_schema_tokens']:.0f} |"
        ),
        (
            f"| Toolset-scoped (`core` + target) | {scoped['top1_accuracy'] * 100:.1f}% "
            f"| {scoped['acceptable_top1_accuracy'] * 100:.1f}% "
            f"| {scoped['top3_accuracy'] * 100:.1f}% "
            f"| {scoped['mrr']:.3f} "
            f"| {scoped['mean_exposed_tools']:.1f} "
            f"| {scoped['mean_schema_tokens']:.0f} |"
        ),
        "",
        f"**Schema Token Reduction:** {results['token_reduction_pct']:.2f}%",
        "",
        "## Per-Toolset Breakdown",
        "",
        "| Toolset | Queries | Full Top-1 | Scoped Top-1 | Full MRR | Scoped MRR | Scoped Tools | Scoped Tokens | Token Reduction |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ts, data in results["per_toolset"].items():
        f_ts = data["full"]
        s_ts = data["scoped"]
        lines.append(
            f"| `{ts}` | {data['count']} "
            f"| {f_ts['top1_accuracy'] * 100:.1f}% "
            f"| {s_ts['top1_accuracy'] * 100:.1f}% "
            f"| {f_ts['mrr']:.3f} "
            f"| {s_ts['mrr']:.3f} "
            f"| {s_ts['mean_exposed_tools']:.0f} "
            f"| {s_ts['mean_schema_tokens']:.0f} "
            f"| {data['token_reduction_pct']:.2f}% |"
        )

    for label, key in (
        ("Misclassified Cases (Full 60-Tool Catalog)", "full_catalog"),
        ("Misclassified Cases (Toolset-Scoped Catalog)", "scoped_catalog"),
    ):
        misses = results[key]["misclassified_cases"]
        lines.extend(["", f"## {label} ({len(misses)})", ""])
        if not misses:
            lines.append("None.")
        else:
            lines.append("| ID | Toolset | Expected | Predicted | Top-3 |")
            lines.append("|---|---|---|---|---|")
            for m in misses:
                top3_str = ", ".join(f"`{t}`" for t in m["top3"])
                lines.append(
                    f"| `{m['id']}` | `{m['toolset']}` | `{m['expected_tool']}` "
                    f"| `{m['predicted_tool']}` | {top3_str} |"
                )

    return "\n".join(lines) + "\n"


def write_results(results: dict[str, Any], out_dir: Path) -> None:
    """Write ``tool_selection_results.json`` and ``tool_selection_results.md``."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "tool_selection_results.json"
    md_path = out_dir / "tool_selection_results.md"
    json_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(format_markdown_report(results), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate 30-query tool selection on Full vs Toolset-scoped catalogs."
    )
    parser.add_argument(
        "--mode",
        choices=("offline", "llm"),
        default="offline",
        help="Evaluation mode: deterministic BM25 ('offline') or OpenAI API ('llm').",
    )
    parser.add_argument(
        "--cases",
        type=Path,
        default=DEFAULT_CASES_PATH,
        help="Path to tool selection cases JSON.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for JSON and Markdown reports.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="OpenAI model name when --mode llm is used.",
    )
    args = parser.parse_args()

    if args.mode == "offline":
        results = run_offline_eval(cases_path=args.cases, out_dir=args.out)
    else:
        results = run_llm_eval(cases_path=args.cases, out_dir=args.out, model=args.model)

    print(format_markdown_report(results))


if __name__ == "__main__":
    main()
