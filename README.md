<div align="center">

<p align="center">
  <a href="README.md">English</a> | <a href="README.ko.md">한국어</a>
</p>

# Data-Analyze-MCP

**An MCP data-analysis server giving LLM clients 60 deterministic profiling, preprocessing, statistical, ML, and accessibility-checked visualization tools.**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/MCP-FastMCP-green.svg" alt="FastMCP">
  <a href="#mcp-server-tools-60-total"><img src="https://img.shields.io/badge/Tools-60-2a78d6.svg" alt="60 Tools"></a>
  <img src="https://img.shields.io/badge/Claude-Desktop%20%7C%20Code-d97757.svg" alt="Claude Desktop and Code">
  <a href="https://github.com/chaeminyoon/Data-Analyze-MCP/actions/workflows/ci.yml"><img src="https://github.com/chaeminyoon/Data-Analyze-MCP/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-lightgrey.svg" alt="License: MIT"></a>
</p>

[Quick Start](#quick-start) · [Demo](#demo) · [Chart Themes](#chart-themes) · [Workflows](#common-workflows) · [Case Study](docs/CASE_STUDY.md) · [Tool List](#mcp-server-tools-60-total) · [LLM Integration](docs/LLM_INTEGRATION.md)

<img src="docs/images/showcase.png" alt="Charts and themes generated from natural-language requests" width="90%">

</div>

---

## At a Glance

|  |  |  |
|---|---|---|
| **60** specialist tools · 11 domain modules | **5** accessibility-validated chart themes | **2** LLM backends (Claude · OpenAI) |
| **58** tests · **4**-way CI matrix | **0**-dependency palette validator | **~4.2K** LOC (`src/`) |

The LLM chooses which tool and arguments to call, while the server owns every pandas/scikit-learn/matplotlib computation and enforces palette accessibility checks in CI.

## Key Features

- **Rule-based auto-visualization**: `recommend_visualizations` inspects column types (`numeric`, `categorical`, `datetime`, `ID`) and returns ranked chart recommendations with executable `tool_call` payloads; `plot_auto` renders directly.
- **5 chart themes with CI-enforced accessibility**: `modern` (default), `dark`, `minimal`, `vibrant`, and `classic` (legacy). Every non-classic palette passes OKLCH lightness/chroma bounds, adjacent-pair separation ($\Delta E \ge 25$ under protan/deutan/tritan CVD simulation), and 3:1 background contrast in [`palette_check.py`](src/data_analysis/palette_check.py) on every commit.
- **60 domain-grouped tools**: Profiling, missingness/outlier preprocessing, feature engineering, static & interactive charts, Pareto/waterfall/slope comparisons, hypothesis tests, and ML model comparison/calibration/learning-curve diagnostics.
- **Multilingual support (English & Korean)**: Handles UTF-8 and Korean column names with automatic CJK font fallback and configurable client system prompts.
- **Three output paths**: Inline MCP `ImageContent` (base64 PNG) via `view_chart`, auto-opened OS viewer for CLI runs, and a 3-second-polling web gallery (`data-analysis-viewer` at `:8400`).
- **Safe edge-case handling**: Empty files, all-NaN columns, single-class targets, and missing optional dependencies (`xgboost`) return structured `isError` responses so the LLM can recover instead of crashing the server.

## Demo

Unedited outputs from a live session against `house_price.csv` (full MCP request/response JSON in [docs/LLM_INTEGRATION.md](docs/LLM_INTEGRATION.md)):

1. **Profile & detect outliers**: `get_dataset_info` + `detect_outliers` identify `545 rows x 12 columns` and `34` price outliers (`6.2%`).
2. **Clean & compare before/after**: `remove_outliers -> plot_before_after -> view_chart` drops the upper tail above `1.3M` and reduces the dataset to `(511, 12)`.

<div align="center"><img src="docs/images/demo_before_after.png" width="88%" alt="Before and after outlier removal comparison"></div>

3. **Recommend & plot**: `recommend_visualizations -> plot_auto -> view_chart` highlights that area-price correlation rose from `|r| = 0.33` to `0.80` after outlier removal.

<div align="center"><img src="docs/images/demo_scatter.png" width="72%" alt="Area vs price scatter plot after outlier removal"></div>

## Chart Themes

Switch themes mid-conversation (`set_chart_style`) or at startup via `MCP_CHART_THEME`:

| dark | minimal | vibrant |
|:---:|:---:|:---:|
| <img src="docs/images/demo_dark.png" width="100%" alt="Dark chart theme"> | <img src="docs/images/demo_minimal.png" width="100%" alt="Minimal chart theme"> | <img src="docs/images/demo_vibrant.png" width="100%" alt="Vibrant chart theme"> |

Palette slot ordering in [`theming.py`](src/data_analysis/theming.py) is computed via exhaustive search to maximize minimum adjacent CVD distance; reordering colors breaks `pytest`. Categories above 8 levels fold into `'Other'` (`fold_other`) or `plot_small_multiples`, and dual y-axes are omitted by design.

## Common Workflows

| Goal | Tool chain |
|---|---|
| Audit an unfamiliar CSV | `profile_dataset -> plot_missingness -> find_duplicates -> recommend_visualizations -> plot_auto` |
| Report & slide deck graphics | `set_chart_style("minimal") -> plot_pareto -> plot_stacked_bar(normalize=True) -> stat_tile` |
| Supervised ML diagnostics | `compare_models -> tune_hyperparameters -> plot_learning_curve -> plot_roc_pr -> plot_calibration -> plot_residuals` |
| Single business metric / variance | `plot_waterfall` (per-item deltas), `plot_pivot_heatmap`, `plot_slope`, or `stat_tile` (single number) |

<div align="center"><img src="docs/images/maritime/missingness.png" width="88%" alt="Two-panel missingness diagnostic on NDBC buoy data"></div>
<div align="center"><sub>Live run (NDBC buoy data): column missing rates (left) and row-order missingness matrix (right) exposing time-block sensor outages.</sub></div>

For a complete 6-chapter walkthrough on real NOAA buoy (`47,137` rows) and KMST maritime verdict (`139` cases) datasets, see **[docs/CASE_STUDY.md](docs/CASE_STUDY.md)** (reproducible via `python examples/maritime_case_study.py`).

<div align="center"><img src="docs/images/maritime/showcase.png" width="88%" alt="Six-chapter maritime case study charts"></div>

## Quick Start

```bash
git clone https://github.com/chaeminyoon/Data-Analyze-MCP.git
cd Data-Analyze-MCP
pip install -e .                        # server + client + viewer
python generate_all_test_data.py        # optional 3 demo datasets
```

### Claude Desktop / Claude Code

Add to `claude_desktop_config.json` or `.mcp.json`:

```json
{
  "mcpServers": {
    "data-analysis": {
      "command": "data-analysis"
    }
  }
}
```

### Bundled OpenAI Client & Web Viewer

```bash
export OPENAI_API_KEY=sk-... MODEL_NAME=gpt-4o-mini
python data_client.py            # CLI client (set AUTO_OPEN_RESULTS=0 to disable auto-open)
data-analysis-viewer            # live web results gallery at http://127.0.0.1:8400
```

## MCP Server Tools (60 Total)

<details>
<summary><b>Exploration & Profiling</b> (4)</summary>

| Tool | Description |
|---|---|
| `get_dataset_info` | Basic dataset info (shape, dtypes, missing values) |
| `profile_dataset` | Comprehensive profiling (statistics, correlations, distributions) |
| `detect_data_types` | Automatic column-role classification (numeric/categorical/datetime/ID/text) |
| `find_duplicates` | Detect and count duplicate rows |
</details>

<details>
<summary><b>Preprocessing</b> (5)</summary>

| Tool | Description |
|---|---|
| `handle_missing_values` | Missing-value handling (mean, median, mode, drop, ffill) |
| `detect_outliers` | Outlier detection (IQR, Z-score) |
| `remove_outliers` | Outlier removal (all detected) |
| `encode_categorical` | Categorical encoding (Label, One-hot) |
| `scale_features` | Scaling (Standard, MinMax) |
</details>

<details>
<summary><b>Feature Engineering</b> (3)</summary>

| Tool | Description |
|---|---|
| `create_derived_feature` | Formula-based derived columns (`df.eval`) |
| `create_polynomial_features` | Polynomial & interaction features |
| `extract_datetime_features` | Datetime features (year, month, dayofweek, ...) |
</details>

<details open>
<summary><b>Auto Visualization</b> (2)</summary>

| Tool | Description |
|---|---|
| `recommend_visualizations` | Classifies column roles and returns reasoned chart recommendations + executable `tool_call` |
| `plot_auto` | Auto-selects and renders a chart from 1–3 columns (`interactive` supported) |
</details>

<details>
<summary><b>Chart Style</b> (2)</summary>

| Tool | Description |
|---|---|
| `list_chart_styles` | Available themes and the active theme |
| `set_chart_style` | Switch active theme (`modern`/`dark`/`minimal`/`vibrant`/`classic`) |
</details>

<details>
<summary><b>Visualization</b> (15)</summary>

| Tool | Description |
|---|---|
| `plot_histogram` / `plot_boxplot` / `plot_scatter` | Customizable core plots |
| `plot_before_after` | Before/after preprocessing side by side on shared axes |
| `plot_line` | Time-series lines (grouping, resampling, `interactive`) |
| `plot_rolling` | Raw series (muted) + moving average (primary) |
| `plot_bar` | Categorical frequency/aggregate bars (`top_n`, `interactive`) |
| `plot_correlation_heatmap` | Correlation heatmap (diverging ramp) |
| `plot_pivot_heatmap` | Category x category x numeric aggregate heatmap |
| `plot_hexbin` | Density hexbin plot for high-density numeric pairs |
| `analyze_target_distribution` | Target distribution + imbalance detection |
| `plot_interactive_scatter/histogram/boxplot/heatmap` | Interactive Plotly HTML (zoom & hover) |
</details>

<details>
<summary><b>Composition & Comparison</b> (6)</summary>

| Tool | Description |
|---|---|
| `plot_stacked_bar` | Stacked bars (100% normalization, `'Other'` folding above 9 levels) |
| `plot_area` | Stacked area over time (resampling supported) |
| `plot_slope` | Slope chart comparing two time points with direct endpoint labels |
| `plot_small_multiples` | Mini charts per category on shared axes |
| `plot_pareto` | Pareto chart on a single % axis |
| `plot_waterfall` | Waterfall breakdown of positive/negative contributions |
</details>

<details>
<summary><b>Distribution & Data Quality</b> (5)</summary>

| Tool | Description |
|---|---|
| `plot_ecdf` | Empirical CDF for exact percentile reading |
| `plot_violin` | Violin plot with embedded quartiles |
| `plot_missingness` | 2-panel missingness diagnostic (column rates + row-order matrix) |
| `plot_qq` | Q-Q plot paired with `test_normality` |
| `stat_tile` | Hero-number card when a single metric answers the question |
</details>

<details>
<summary><b>Machine Learning</b> (8)</summary>

| Tool | Description |
|---|---|
| `compare_models` | RandomForest / XGBoost / LogisticRegression / Linear comparison |
| `evaluate_model` | Confusion matrix, feature importance, detailed metrics |
| `tune_hyperparameters` | GridSearchCV / RandomizedSearchCV |
| `plot_roc_pr` | ROC + PR curves side by side (multiclass OvR supported) |
| `plot_calibration` | Reliability curve for thresholded probability decisions |
| `plot_feature_importance` | Horizontal bar chart of model importances or `|coefficients|` |
| `plot_residuals` | Residuals vs. predicted + residual distribution |
| `plot_learning_curve` | Train vs. validation score curves across sample sizes |
</details>

<details>
<summary><b>Statistical Analysis</b> (6)</summary>

| Tool | Description |
|---|---|
| `calculate_correlation` | Pearson / Spearman / Kendall |
| `test_normality` | Shapiro-Wilk normality test |
| `test_ttest` / `test_anova` | Group-mean comparisons |
| `test_chi_square` | Categorical independence test |
| `calculate_confidence_interval` | Confidence interval of the mean |
</details>

<details>
<summary><b>Data & Results Management</b> (4)</summary>

| Tool | Description |
|---|---|
| `list_cached_datasets` / `clear_cache` | In-memory dataset cache management |
| `view_chart` | Display a chart inline in chat (`ImageContent`) |
| `list_outputs` | List generated outputs (newest first) |
</details>

## Architecture & Engineering Notes

```mermaid
graph LR
    classDef blue fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef purple fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef orange fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef green fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef gray fill:#fafafa,stroke:#333,stroke-width:2px

    User((User))
    subgraph Client [Client Layer]
        Agent[Claude or<br/>LangGraph Agent]
    end
    LLM[LLM Engine<br/>Claude / OpenAI]
    subgraph MCPLayer [MCP Server]
        Server[FastMCP<br/>60 Tools]
        Theme[Chart<br/>Themes]
        Cache[Dataset<br/>Cache]
    end
    Files[(CSV · PNG · HTML)]
    Viewer[Results Gallery<br/>:8400]

    User <-->|natural language| Agent
    Agent <-->|prompt/response| LLM
    Agent <-->|MCP tools/call| Server
    Server <--> Cache
    Server <--> Theme
    Server <-->|read/write| Files
    Files -->|live refresh| Viewer
    Viewer --> User

    class User gray
    class Agent blue
    class LLM orange
    class Server,Cache,Theme purple
    class Files,Viewer green
```

- **Accessibility as a CI gate**: [`palette_check.py`](src/data_analysis/palette_check.py) implements sRGB→OKLab, CIELAB (D65), Machado 2009 CVD matrices, and WCAG relative luminance from published equations with zero external dependencies; `pytest` rejects any color regression.
- **Managing 60-tool schema overhead**: All 60 tools are organized into 11 domain modules under [`src/data_analysis/tools/`](src/data_analysis/tools) and grouped into 5 toolsets (`core`, `preprocessing`, `viz`, `stats`, `ml`). Exposing all 60 schemas adds ~6,499 schema tokens; `--toolsets` / `MCP_TOOLSETS` lets clients load only the required domains (68.5% average schema token reduction across our 30-query suite).
- **Graceful degradation**: Optional dependencies such as `xgboost` degrade cleanly inside [`ml.py`](src/data_analysis/tools/ml.py) unless explicitly requested, and edge inputs (`test_edge_cases.py`) return explicit `isError` diagnostics.

## Tool Selection Benchmark & Toolset Filtering

Start the server with `--toolsets` or `MCP_TOOLSETS` to expose only specific domains while keeping `core` (`exploration`, `results`, `style`) or all 60 tools (default when omitted) available:

```bash
python -m data_analysis --toolsets core,ml         # 18 tools (~1,233 schema tokens)
MCP_TOOLSETS=core,stats python -m data_analysis    # 16 tools (~746 schema tokens)
python -m data_analysis --toolsets core --list-tools
```

30-query deterministic offline BM25 evaluation ([`benchmarks/tool_selection_eval.py`](benchmarks/tool_selection_eval.py), [`benchmarks/results/tool_selection_results.md`](benchmarks/results/tool_selection_results.md)) across all 11 modules and 5 toolsets:

| Regime | Top-1 Accuracy | Top-3 Accuracy | MRR | Mean Exposed Tools | Mean Schema Tokens |
|---|---:|---:|---:|---:|---:|
| Full catalog (60 tools) | 93.3% (28/30) | 96.7% | 0.956 | 60.0 | 6,499 |
| Toolset-scoped (`core` + target) | 90.0% (27/30) | 96.7% | 0.942 | 22.8 | 2,048 (-68.50%) |

BM25 misclassified `q08` (`detect_outliers`, semantic wording without the word "outlier") and `q27` (`compare_models`, whose schema omits model family names listed in `tune_hyperparameters`), plus `q09` (`remove_outliers` vs `detect_outliers`) in scoped mode. Run `--mode llm` with `OPENAI_API_KEY` set for live function-calling validation.

## Quality & Testing

- **4-way CI matrix**: Python `3.11` / `3.12` × pandas `2.2` / `3.0` ([ci.yml](.github/workflows/ci.yml)), verifying both `object` and `str` string dtype behavior.
- **76 tests + `ruff` lint**: Headless rendering tested via `MPLBACKEND=Agg`.
- **Reproducible media**: README images are generated directly by [`scripts/generate_demo_images.py`](scripts/generate_demo_images.py) and [`examples/maritime_case_study.py`](examples/maritime_case_study.py).

```bash
pip install -e ".[dev]"
ruff check src tests benchmarks
pytest -q
```

## Limitations

- **Offline lexical router vs. live LLM eval**: The default `--mode offline` benchmark evaluates deterministic BM25 scoring over FastMCP schemas rather than live LLM reasoning; `--mode llm` requires `OPENAI_API_KEY` and was not executed in CI.
- **In-memory pandas scale ceiling**: Datasets are loaded into an in-memory cache (`pandas.DataFrame`), which suits single-node CSV analytics (tens of thousands to ~1M rows) rather than out-of-core or distributed tables.
- **60-tool schema context overhead**: Exposing all 60 tool definitions consumes ~6,499 schema tokens per turn; clients with tight context budgets should pass `--toolsets` or `MCP_TOOLSETS` to reduce exposed schemas by 30.9%–94.6% depending on domain.

## Configuration & Documentation

| Variable | Default | Description |
|---|---|---|
| `MCP_CHART_THEME` | `modern` | Startup chart theme (`modern`/`dark`/`minimal`/`vibrant`/`classic`) |
| `MCP_TOOLSETS` | unset (all 60) | Comma-separated toolsets (`core`, `preprocessing`, `viz`, `stats`, `ml`, `all`) |
| `MCP_OUTPUT_DIR` | `outputs/` | Chart and export output directory |
| `MODEL_NAME` | `gpt-4o-mini` | Model ID for `data_client.py` |
| `AUTO_OPEN_RESULTS` | `1` | Auto-open charts in OS viewer (`0` = off) |
| `MCP_CLASSIFICATION_MAX_UNIQUE` | `10` | Target cardinality threshold for classification vs. regression |

- [LLM Integration Guide](docs/LLM_INTEGRATION.md) — Claude/OpenAI setup and full captured 4-turn MCP JSON
- [Maritime Case Study (6 Chapters)](docs/CASE_STUDY.md) — Full walkthrough on NOAA buoy & KMST verdict data
- [Session Replay](examples/demo_session.py) · [Case Study Script](examples/maritime_case_study.py)
