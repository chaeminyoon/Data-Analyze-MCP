# Tool Selection Benchmark (offline mode, 30 queries)

| Regime | Top-1 Accuracy | Acceptable Top-1 | Top-3 Accuracy | MRR | Mean Exposed Tools | Mean Schema Tokens |
|---|---:|---:|---:|---:|---:|---:|
| Full (60 tools) | 93.3% | 93.3% | 96.7% | 0.956 | 60.0 | 6499 |
| Toolset-scoped (`core` + target) | 90.0% | 90.0% | 96.7% | 0.942 | 22.8 | 2048 |

**Schema Token Reduction:** 68.50%

## Per-Toolset Breakdown

| Toolset | Queries | Full Top-1 | Scoped Top-1 | Full MRR | Scoped MRR | Scoped Tools | Scoped Tokens | Token Reduction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `core` | 6 | 100.0% | 100.0% | 1.000 | 1.000 | 10 | 351 | 94.60% |
| `preprocessing` | 6 | 83.3% | 66.7% | 0.917 | 0.833 | 18 | 1082 | 83.35% |
| `viz` | 10 | 100.0% | 100.0% | 1.000 | 1.000 | 38 | 4491 | 30.90% |
| `stats` | 4 | 100.0% | 100.0% | 1.000 | 1.000 | 16 | 746 | 88.52% |
| `ml` | 4 | 75.0% | 75.0% | 0.792 | 0.812 | 18 | 1233 | 81.03% |

## Misclassified Cases (Full 60-Tool Catalog) (2)

| ID | Toolset | Expected | Predicted | Top-3 |
|---|---|---|---|---|
| `q08` | `preprocessing` | `detect_outliers` | `plot_ecdf` | `plot_ecdf`, `detect_outliers`, `handle_missing_values` |
| `q27` | `ml` | `compare_models` | `tune_hyperparameters` | `tune_hyperparameters`, `plot_roc_pr`, `plot_before_after` |

## Misclassified Cases (Toolset-Scoped Catalog) (3)

| ID | Toolset | Expected | Predicted | Top-3 |
|---|---|---|---|---|
| `q08` | `preprocessing` | `detect_outliers` | `handle_missing_values` | `handle_missing_values`, `detect_outliers`, `find_duplicates` |
| `q09` | `preprocessing` | `remove_outliers` | `detect_outliers` | `detect_outliers`, `remove_outliers`, `create_derived_feature` |
| `q27` | `ml` | `compare_models` | `plot_roc_pr` | `plot_roc_pr`, `tune_hyperparameters`, `evaluate_model` |
