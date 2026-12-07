<div align="center">

<p align="center">
  <a href="README.md">English</a> | <a href="README.ko.md">한국어</a>
</p>

# Data-Analyze-MCP

**LLM 클라이언트에 프로파일링, 전처리, 통계, ML 진단, 접근성 검증 시각화 도구 60종을 제공하는 MCP 데이터 분석 서버**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/MCP-FastMCP-green.svg" alt="FastMCP">
  <a href="#mcp-server-tools-60-total"><img src="https://img.shields.io/badge/Tools-60-2a78d6.svg" alt="60 Tools"></a>
  <img src="https://img.shields.io/badge/Claude-Desktop%20%7C%20Code-d97757.svg" alt="Claude Desktop and Code">
  <a href="https://github.com/chaeminyoon/Data-Analyze-MCP/actions/workflows/ci.yml"><img src="https://github.com/chaeminyoon/Data-Analyze-MCP/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-lightgrey.svg" alt="License: MIT"></a>
</p>

[빠른 시작](#quick-start) · [시연](#demo) · [차트 테마](#chart-themes) · [활용 흐름](#활용-흐름) · [사례 연구](docs/CASE_STUDY.ko.md) · [도구 목록](#mcp-server-tools-60-total) · [LLM 연동 가이드](docs/LLM_INTEGRATION.ko.md)

<img src="docs/images/showcase.png" alt="자연어 요청으로 생성된 차트와 테마 예시" width="90%">

</div>

---

## 한눈에 보기

|  |  |  |
|---|---|---|
| **60** 전문 도구 · 11 도메인 모듈 | **5** 접근성 검증 차트 테마 | **2** LLM 백엔드 (Claude · OpenAI) |
| **58** 테스트 · CI **4** 조합 매트릭스 | **0** 외부 의존성 팔레트 검증기 | **~4.2K** LOC (`src/`) |

LLM은 호출할 도구와 인자만 선택하고, 실제 연산(pandas/scikit-learn/matplotlib)과 팔레트 접근성 검증은 모두 서버와 CI가 책임집니다.

## 핵심 기능

- **규칙 기반 자동 시각화**: `recommend_visualizations`가 컬럼 역할(수치/범주/날짜/ID)을 판별해 근거 있는 차트와 실행 가능한 `tool_call`을 반환하고 `plot_auto`가 즉시 렌더링합니다.
- **CI 검증을 통과한 5종 차트 테마**: `modern`(기본), `dark`, `minimal`, `vibrant`, `classic`(레거시)을 지원합니다. `classic` 외 모든 팔레트는 순수 파이썬 검증기([`palette_check.py`](src/data_analysis/palette_check.py))에서 OKLCH 명도/채도 하한, 3종 색각이상 시뮬레이션 인접쌍 분리($\Delta E \ge 25$), 3:1 배경 대비를 `pytest`로 매 커밋 검사합니다.
- **11개 도메인 60개 도구**: 프로파일링, 결측·이상치 전처리, 파생변수, 정적·인터랙티브 차트, 파레토·워터폴·슬로프 비교, 가설검정, ML 모델 비교·캘리브레이션·학습 곡선 진단을 제공합니다.
- **다국어 지원(영어·한국어)**: UTF-8 및 한글 컬럼명, CJK 폰트 폴백을 자동 처리하며 클라이언트 시스템 프롬프트는 설정으로 바꿀 수 있습니다.
- **세 가지 결과 확인 경로**: `view_chart`의 대화창 인라인 MCP `ImageContent`(base64 PNG), CLI OS 뷰어 자동 오픈, 3초 폴링 웹 갤러리(`data-analysis-viewer`, `:8400`)를 제공합니다.
- **엣지 입력 방어**: 빈 파일, 전체 NaN 컬럼, 단일 클래스 타깃, 선택 패키지(`xgboost`) 미설치 시 크래시 대신 구조화된 `isError` 메시지를 반환해 LLM이 복구할 수 있습니다.

## Demo

`house_price.csv` 실제 세션의 무편집 출력입니다(전체 MCP JSON은 [docs/LLM_INTEGRATION.ko.md](docs/LLM_INTEGRATION.ko.md) 참고).

1. **데이터 파악 및 이상치 탐지**: `get_dataset_info` + `detect_outliers`가 `545행 x 12컬럼`과 `price` 컬럼 이상치 `34건(6.2%)`을 탐지합니다.
2. **이상치 제거 및 전후 비교**: `remove_outliers -> plot_before_after -> view_chart`가 `130만` 이상 꼬리를 제거하고 `(511, 12)`로 정제한 전후 비교 차트를 출력합니다.

<div align="center"><img src="docs/images/demo_before_after.png" width="88%" alt="이상치 제거 전후 비교 차트"></div>

3. **자동 추천 시각화**: `recommend_visualizations -> plot_auto -> view_chart`가 이상치 제거 전 `|r|=0.33`에서 제거 후 `0.80`으로 올라간 `area-price` 산점도를 생성합니다.

<div align="center"><img src="docs/images/demo_scatter.png" width="72%" alt="이상치 제거 후 면적-가격 산점도"></div>

## Chart Themes

대화 중 `set_chart_style` 또는 서버 시작 시 `MCP_CHART_THEME` 환경변수로 테마를 바꿀 수 있습니다.

| dark | minimal | vibrant |
|:---:|:---:|:---:|
| <img src="docs/images/demo_dark.png" width="100%" alt="다크 테마"> | <img src="docs/images/demo_minimal.png" width="100%" alt="미니멀 테마"> | <img src="docs/images/demo_vibrant.png" width="100%" alt="바이브런트 테마"> |

[`theming.py`](src/data_analysis/theming.py)의 시리즈 색상 순서는 인접쌍 최소 CVD 거리를 최대화하는 전수 탐색 결과이므로 임의로 재정렬하면 접근성 테스트가 실패합니다. 8색을 초과하는 범주는 `'Other'` 접기(`fold_other`)나 `plot_small_multiples`로 분할하며, 이중 y축 도구는 의도적으로 제외했습니다.

## 활용 흐름

| 목적 | 권장 도구 체인 |
|---|---|
| 낯선 CSV 빠른 감사 | `profile_dataset -> plot_missingness -> find_duplicates -> recommend_visualizations -> plot_auto` |
| 보고서·발표 차트 생성 | `set_chart_style("minimal") -> plot_pareto -> plot_stacked_bar(normalize=True) -> stat_tile` |
| 지도학습 모델 진단 | `compare_models -> tune_hyperparameters -> plot_learning_curve -> plot_roc_pr -> plot_calibration -> plot_residuals` |
| 기여도·단일 핵심 지표 | `plot_waterfall` (항목별 증감), `plot_pivot_heatmap`, `plot_slope`, `stat_tile` (단일 수치) |

<div align="center"><img src="docs/images/maritime/missingness.png" width="88%" alt="NDBC 부이 데이터 결측 진단"></div>
<div align="center"><sub>실행 예 (NDBC 부이 데이터): 컬럼별 결측률(좌)과 행 순서 결측 매트릭스(우)에서 시간대 블록 단위 센서 누락 패턴을 확인합니다.</sub></div>

NOAA 부이(`47,137행`)와 해양안전심판원 재결(`139건`) 실측 데이터를 6개 장으로 풀어낸 전체 분석 사례는 **[docs/CASE_STUDY.ko.md](docs/CASE_STUDY.ko.md)**(`python examples/maritime_case_study.py`)에 정리했습니다.

<div align="center"><img src="docs/images/maritime/showcase.png" width="88%" alt="해양 데이터 6장 사례 연구 요약"></div>

## Quick Start

```bash
git clone https://github.com/chaeminyoon/Data-Analyze-MCP.git
cd Data-Analyze-MCP
pip install -e .                        # 서버 + 클라이언트 + 뷰어 설치
python generate_all_test_data.py        # 데모 데이터 3종 생성 (선택)
```

### Claude Desktop / Claude Code

`claude_desktop_config.json` 또는 `.mcp.json`:

```json
{
  "mcpServers": {
    "data-analysis": {
      "command": "data-analysis"
    }
  }
}
```

### 동봉 OpenAI 클라이언트 및 결과 갤러리

```bash
export OPENAI_API_KEY=sk-... MODEL_NAME=gpt-4o-mini
python data_client.py            # CLI 클라이언트 (자동 뷰어 끄기: AUTO_OPEN_RESULTS=0)
data-analysis-viewer            # 실시간 결과 갤러리 (http://127.0.0.1:8400)
```

## MCP Server Tools (60 Total)

<details>
<summary><b>Exploration & Profiling</b> (4)</summary>

| Tool | Description |
|---|---|
| `get_dataset_info` | 데이터셋 기본 정보 (shape, dtypes, 결측치) |
| `profile_dataset` | 종합 프로파일링 (통계량, 상관관계, 분포) |
| `detect_data_types` | 컬럼 역할 자동 분류 (수치/범주/날짜/ID/텍스트) |
| `find_duplicates` | 중복 행 탐지 및 카운트 |
</details>

<details>
<summary><b>Preprocessing</b> (5)</summary>

| Tool | Description |
|---|---|
| `handle_missing_values` | 결측치 처리 (mean, median, mode, drop, ffill) |
| `detect_outliers` | 이상치 탐지 (IQR, Z-score) |
| `remove_outliers` | 이상치 제거 (탐지된 전체) |
| `encode_categorical` | 범주형 인코딩 (Label, One-hot) |
| `scale_features` | 스케일링 (Standard, MinMax) |
</details>

<details>
<summary><b>Feature Engineering</b> (3)</summary>

| Tool | Description |
|---|---|
| `create_derived_feature` | 수식 기반 파생 변수 (`df.eval`) |
| `create_polynomial_features` | 다항·교호작용 피처 |
| `extract_datetime_features` | 날짜/시간 피처 (year, month, dayofweek 등) |
</details>

<details open>
<summary><b>Auto Visualization</b> (2)</summary>

| Tool | Description |
|---|---|
| `recommend_visualizations` | 컬럼 역할을 분류하고 근거 있는 차트 추천과 실행 가능한 `tool_call` 반환 |
| `plot_auto` | 컬럼 1~3개로 차트 자동 선택·렌더링 (`interactive` 지원) |
</details>

<details>
<summary><b>Chart Style</b> (2)</summary>

| Tool | Description |
|---|---|
| `list_chart_styles` | 사용 가능한 테마 목록과 현재 테마 |
| `set_chart_style` | 이후 모든 차트의 디자인 전환 (`modern`/`dark`/`minimal`/`vibrant`/`classic`) |
</details>

<details>
<summary><b>Visualization</b> (15)</summary>

| Tool | Description |
|---|---|
| `plot_histogram` / `plot_boxplot` / `plot_scatter` | 커스터마이징 가능한 기본 차트 |
| `plot_before_after` | 전처리 전후를 동일 축으로 나란히 비교 |
| `plot_line` | 시계열 라인 (그룹·리샘플링, `interactive`) |
| `plot_rolling` | 원시 시계열(뮤트) + 이동평균(강조) |
| `plot_bar` | 범주 빈도/집계 막대 (`top_n`, `interactive`) |
| `plot_correlation_heatmap` | 상관관계 히트맵 (다이버징 램프) |
| `plot_pivot_heatmap` | 범주×범주×수치 집계 히트맵 |
| `plot_hexbin` | 고밀도 수치 쌍용 헥스빈 밀도 플롯 |
| `analyze_target_distribution` | 타깃 분포 + 불균형 탐지 |
| `plot_interactive_scatter/histogram/boxplot/heatmap` | 인터랙티브 Plotly HTML (줌·호버) |
</details>

<details>
<summary><b>Composition & Comparison</b> (6)</summary>

| Tool | Description |
|---|---|
| `plot_stacked_bar` | 스택 막대 (100% 정규화, 9레벨 이상 `'Other'` 접기) |
| `plot_area` | 시간별 스택 영역 (리샘플링 지원) |
| `plot_slope` | 두 시점 간 항목별 변화 슬로프 차트 |
| `plot_small_multiples` | 공유 축 기반 카테고리별 소형 다중 차트 |
| `plot_pareto` | 단일 % 축 파레토 차트 |
| `plot_waterfall` | 증감 기여도 분해 워터폴 차트 |
</details>

<details>
<summary><b>Distribution & Data Quality</b> (5)</summary>

| Tool | Description |
|---|---|
| `plot_ecdf` | 정확한 백분위를 읽는 경험적 누적분포 |
| `plot_violin` | 사분위 내장 바이올린 플롯 |
| `plot_missingness` | 결측 진단 2패널 (컬럼별 결측률 + 행 순서 매트릭스) |
| `plot_qq` | `test_normality`와 짝을 이루는 Q-Q 플롯 |
| `stat_tile` | 단일 숫자가 답일 때 사용하는 핵심 수치 카드 |
</details>

<details>
<summary><b>Machine Learning</b> (8)</summary>

| Tool | Description |
|---|---|
| `compare_models` | RandomForest / XGBoost / LogisticRegression / Linear 비교 |
| `evaluate_model` | Confusion Matrix, Feature Importance, 상세 지표 |
| `tune_hyperparameters` | GridSearchCV / RandomizedSearchCV |
| `plot_roc_pr` | ROC + PR 커브 병렬 표시 (다중클래스 OvR 지원) |
| `plot_calibration` | 임계값 의사결정 전제용 캘리브레이션 커브 |
| `plot_feature_importance` | 중요도/`|계수|` 수평 막대 |
| `plot_residuals` | 잔차 vs 예측 + 잔차 분포 |
| `plot_learning_curve` | 데이터 크기별 훈련/검증 점수 학습 곡선 |
</details>

<details>
<summary><b>Statistical Analysis</b> (6)</summary>

| Tool | Description |
|---|---|
| `calculate_correlation` | Pearson / Spearman / Kendall |
| `test_normality` | Shapiro-Wilk 정규성 검정 |
| `test_ttest` / `test_anova` | 그룹 평균 비교 |
| `test_chi_square` | 범주형 독립성 검정 |
| `calculate_confidence_interval` | 평균 신뢰구간 |
</details>

<details>
<summary><b>Data & Results Management</b> (4)</summary>

| Tool | Description |
|---|---|
| `list_cached_datasets` / `clear_cache` | 인메모리 데이터셋 캐시 관리 |
| `view_chart` | 대화창에 차트 인라인 표시 (`ImageContent`) |
| `list_outputs` | 생성된 결과물 목록 (최신순) |
</details>

## 아키텍처 및 설계 노트

```mermaid
graph LR
    classDef blue fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef purple fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef orange fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef green fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef gray fill:#fafafa,stroke:#333,stroke-width:2px

    User((사용자))
    subgraph Client [Client Layer]
        Agent[Claude 또는<br/>LangGraph Agent]
    end
    LLM[LLM Engine<br/>Claude / OpenAI]
    subgraph MCPLayer [MCP Server]
        Server[FastMCP<br/>60 Tools]
        Theme[Chart<br/>Themes]
        Cache[Dataset<br/>Cache]
    end
    Files[(CSV · PNG · HTML)]
    Viewer[결과 갤러리<br/>:8400]

    User <-->|자연어| Agent
    Agent <-->|프롬프트/응답| LLM
    Agent <-->|MCP tools/call| Server
    Server <--> Cache
    Server <--> Theme
    Server <-->|read/write| Files
    Files -->|실시간 갱신| Viewer
    Viewer --> User

    class User gray
    class Agent blue
    class LLM orange
    class Server,Cache,Theme purple
    class Files,Viewer green
```

- **접근성 CI 게이트**: [`palette_check.py`](src/data_analysis/palette_check.py)는 sRGB→OKLab, CIELAB(D65), Machado 2009 색각이상 행렬, WCAG 상대휘도를 외부 의존성 없이 구현해 `pytest`가 색 회귀를 차단합니다.
- **60개 툴 스키마 관리**: 도구는 [`src/data_analysis/tools/`](src/data_analysis/tools) 아래 11개 도메인 모듈로 분리되어 있으며 5개 툴셋(`core`, `preprocessing`, `viz`, `stats`, `ml`)으로 묶입니다. 60개 스키마 전체 노출 시 약 6,499 토큰을 차지하지만 `--toolsets` / `MCP_TOOLSETS`로 필요한 도메인만 로딩할 수 있습니다(30개 질의 기준 스키마 토큰 평균 68.5% 절감).
- **우아한 저하**: `xgboost` 같은 선택 의존성이 없어도 [`ml.py`](src/data_analysis/tools/ml.py)는 나머지 모델로 동작하며, 엣지 케이스(`test_edge_cases.py`)는 `isError` 진단 메시지로 반환됩니다.

## 도구 선택 벤치마크 및 툴셋 필터링

서버 실행 시 `--toolsets` 또는 `MCP_TOOLSETS`로 필요한 도메인만 노출할 수 있습니다(미지정 시 기본값은 60개 전체 등록).

```bash
python -m data_analysis --toolsets core,ml         # 18개 도구 (스키마 약 1,233 토큰)
MCP_TOOLSETS=core,stats python -m data_analysis    # 16개 도구 (스키마 약 746 토큰)
python -m data_analysis --toolsets core --list-tools
```

11개 모듈·5개 툴셋을 포괄하는 30개 질의 결정적 오프라인 BM25 평가([`benchmarks/tool_selection_eval.py`](benchmarks/tool_selection_eval.py), [`benchmarks/results/tool_selection_results.md`](benchmarks/results/tool_selection_results.md)) 결과:

| 구성 | Top-1 정확도 | Top-3 정확도 | MRR | 평균 노출 도구 수 | 평균 스키마 토큰 |
|---|---:|---:|---:|---:|---:|
| 전체 카탈로그 (60개 도구) | 93.3% (28/30) | 96.7% | 0.956 | 60.0 | 6,499 |
| 툴셋 스코핑 (`core` + 대상) | 90.0% (27/30) | 96.7% | 0.942 | 22.8 | 2,048 (-68.50%) |

BM25는 동의어 표현 질의 `q08`(`detect_outliers`), 모델명 키워드가 `tune_hyperparameters` 설명에 포함된 `q27`(`compare_models`), 스코핑 시 `q09`(`remove_outliers` vs `detect_outliers`)를 오분류했습니다. 실제 LLM 함수 호출 검증은 `OPENAI_API_KEY` 설정 후 `--mode llm`으로 실행할 수 있습니다.

## 품질 및 테스트

- **4-way CI 매트릭스**: Python `3.11` / `3.12` × pandas `2.2` / `3.0` 교차 실행([ci.yml](.github/workflows/ci.yml))으로 문자열 dtype(`object` vs `str`) 호환성을 검증합니다.
- **76개 테스트 + `ruff` 린트**: `MPLBACKEND=Agg`로 헤드리스 렌더링을 포함해 검증합니다.
- **재현 가능한 산출물**: README의 모든 데모·사례 이미지는 [`scripts/generate_demo_images.py`](scripts/generate_demo_images.py)와 [`examples/maritime_case_study.py`](examples/maritime_case_study.py)의 실행 결과입니다.

```bash
pip install -e ".[dev]"
ruff check src tests benchmarks
pytest -q
```

## 한계점

- **오프라인 어휘 라우터와 실제 LLM 평가 간 차이**: 기본 `--mode offline`은 FastMCP 스키마에 대한 결정적 BM25 점수만 측정하며, 실제 LLM 추론 정확도는 `OPENAI_API_KEY`를 필요로 하는 `--mode llm`으로 별도 확인해야 합니다.
- **인메모리 pandas 규모 상한**: 데이터셋을 메모리에 캐시(`pandas.DataFrame`)하므로 단일 노드 CSV 분석(수만~약 100만 행 수준)에 적합하며, 분산·디스크 스트리밍 대규모 테이블은 지원하지 않습니다.
- **60개 도구 스키마 컨텍스트 부담**: 전체 도구를 한 번에 노출하면 턴당 약 6,499 스키마 토큰이 소모되므로, 컨텍스트 예산이 제한된 클라이언트는 `--toolsets` 또는 `MCP_TOOLSETS`를 지정해 도메인에 따라 30.9%~94.6%를 절감하는 편이 유리합니다.

## 설정 및 문서

| 환경변수 | 기본값 | 설명 |
|---|---|---|
| `MCP_CHART_THEME` | `modern` | 시작 차트 테마 (`modern`/`dark`/`minimal`/`vibrant`/`classic`) |
| `MCP_TOOLSETS` | 미지정 (전체 60개) | 콤마 구분 툴셋 (`core`, `preprocessing`, `viz`, `stats`, `ml`, `all`) |
| `MCP_OUTPUT_DIR` | `outputs/` | 차트·내보내기 저장 디렉토리 |
| `MODEL_NAME` | `gpt-4o-mini` | `data_client.py` 기본 모델 ID |
| `AUTO_OPEN_RESULTS` | `1` | OS 뷰어 자동 실행 여부 (`0` = 끔) |
| `MCP_CLASSIFICATION_MAX_UNIQUE` | `10` | 분류/회귀 자동 판별 고유값 임계치 |

- [LLM 연동 가이드](docs/LLM_INTEGRATION.ko.md) — Claude/OpenAI 설정 및 실측 4턴 세션 MCP JSON 전문
- [해양 데이터 사례 연구 (6장)](docs/CASE_STUDY.ko.md) — NOAA 부이·KMST 재결 데이터 전체 분석 흐름
- [세션 재현 스크립트](examples/demo_session.py) · [사례 연구 스크립트](examples/maritime_case_study.py)
