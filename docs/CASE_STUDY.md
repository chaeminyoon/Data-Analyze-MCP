<p align="left">
  <a href="CASE_STUDY.md">English</a> | <a href="CASE_STUDY.ko.md">한국어</a> · <a href="../README.md">Back to README</a>
</p>

# Maritime Data Case Study (6 Chapters)

This walkthrough chains `Data-Analyze-MCP` tools into a single analysis over two real datasets: **NOAA NDBC Buoy 46042** (Monterey Bay, 47,137 observations from 2023, auto-downloaded on run) and **139 KMST (Korea Maritime Safety Tribunal) verdicts** (bundled in the repository).

Every chart below is unedited tool output reproduced by one run of [`examples/maritime_case_study.py`](../examples/maritime_case_study.py).

<div align="center"><img src="images/maritime/showcase.png" width="95%" alt="Six-chapter maritime case study montage"></div>

---

## Chapter 1: Trend (Smoothing Without Hiding Raw Data)

```text
"Show me last year's wave-height trend. Clean up the noise but don't erase the raw data."
```

<div align="center"><img src="images/maritime/rolling.png" width="88%" alt="Rolling wave-height trend over raw buoy observations"></div>

`plot_rolling` keeps all 12,585 raw observations visible in muted gray while highlighting the 7-day moving average in the primary color. The Jan–Mar storm season reads cleanly as a trend line while individual storm spikes remain visible. **Design rule:** reserve primary color for emphasis and muted tones for context.

## Chapter 2: Relationships (Handling Dense Overplotting)

<div align="center"><img src="images/maritime/hexbin.png" width="72%" alt="Hexbin density plot of wind speed vs wave height"></div>

`plot_hexbin` replaces a saturated scatter plot when plotting tens of thousands of points. Encoding density along a single-hue sequential ramp (light to dark) reveals that wave-height variance expands as wind speed increases. **Design rule:** encode continuous magnitude with the lightness of one hue rather than multiple hues.

## Chapter 3: Distributions (Statistical Tests + Visual Diagnostics)

<div align="center"><img src="images/maritime/qq.png" width="62%" alt="Q-Q plot showing heavy right tail in wave heights"></div>

`test_normality` (Shapiro-Wilk $p \approx 0$) confirms non-normality, while `plot_qq` shows where it departs: the upper-right tail rises sharply above the reference line, highlighting extreme wave-height events critical for design-load calculations.

## Chapter 4: Predictability (Train vs. Validation Curves)

<div align="center"><img src="images/maritime/learning_curve.png" width="70%" alt="Learning curve showing generalization gap"></div>

`plot_learning_curve` predicts wave height from wind speed, gust, wave period, and pressure, showing validation $R^2 = 0.34$ with a `0.63` train/validation gap. Plotting both curves with $\pm 1\sigma$ bands diagnoses high variance immediately: additional features are needed before scaling data. **Design rule:** render uncertainty bands transparently and always include a legend for two series.

## Chapter 5: Priority and Contribution (Pareto + Waterfall)

<div align="center"><img src="images/maritime/pareto.png" width="80%" alt="Pareto chart of KMST accident types"></div>
<div align="center"><img src="images/maritime/waterfall.png" width="80%" alt="Waterfall breakdown of license suspension months"></div>

`plot_pareto` shows that the top 5 categories (casualties, collision, fire/explosion, grounding, contact) account for 80% of verdicts, sharing a single percentage axis rather than a dual y-axis. `plot_waterfall` decomposes the 201 total months of license suspensions across categories, showing collision (`+52`) and casualties (`+47`) drive nearly half of the total. **Design rule:** place direct labels on bars and reserve palette slots 1 and 2 for positive/negative polarity.

## Chapter 6: Single-Number Answers

<div align="center"><img src="images/maritime/stat_tile.png" width="40%" alt="Stat tile showing 8.18m maximum wave height"></div>

`stat_tile` answers *"What was last year's maximum wave height?"* (`8.18 m`) directly without forcing a multi-axis chart. **Design rule:** omit a chart when a single verified number communicates the answer more clearly.

## Reproduce

```bash
# Auto-downloads buoy data on first run (~4 MB)
python examples/maritime_case_study.py
```
