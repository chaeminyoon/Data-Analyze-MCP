<p align="left">
  <a href="CASE_STUDY.md">English</a> | <a href="CASE_STUDY.ko.md">한국어</a> · <a href="../README.ko.md">README로 돌아가기</a>
</p>

# 해양 데이터 사례 연구 (6장)

실측 데이터 두 종을 대상으로 `Data-Analyze-MCP` 도구들이 하나의 분석 흐름으로 연결되는 과정을 정리한 문서입니다: **NOAA NDBC 46042 부이**(몬터레이만, 2023년 관측 47,137행 — 실행 시 자동 다운로드)와 **해양안전심판원(KMST) 재결 139건**(저장소 동봉).

아래 차트는 모두 [`examples/maritime_case_study.py`](../examples/maritime_case_study.py) 한 번으로 재현되는 무편집 도구 출력입니다.

<div align="center"><img src="images/maritime/showcase.png" width="95%" alt="해양 데이터 6장 사례 연구 요약"></div>

---

## 1장 · 트렌드 (원본을 가리지 않는 스무딩)

```text
"작년 파고 추이 보여줘. 노이즈는 정리하되 원본은 지우지 말고"
```

<div align="center"><img src="images/maritime/rolling.png" width="88%" alt="원시 관측치 위에 표시한 7일 이동평균 파고 추이"></div>

`plot_rolling`은 12,585개 원시 관측치를 옅은 회색으로 유지하고 7일 이동평균만 강조 색으로 표시합니다. 1~3월 폭풍 시즌의 흐름이 읽히면서도 개별 폭풍 스파이크가 지워지지 않습니다. **디자인 규칙:** 강조 색은 핵심 추세에, 무채색은 배경 맥락에 할당해 시각 계층을 분리합니다.

## 2장 · 관계 (대규모 산점도 과밀 해소)

<div align="center"><img src="images/maritime/hexbin.png" width="72%" alt="풍속과 파고의 헥스빈 밀도 분포"></div>

`plot_hexbin`은 만 건이 넘는 데이터에서 점이 뭉개지는 산점도를 대체합니다. 단일 색상의 명도 시퀀스(밝음→어두움)로 밀도를 표현하면 풍속이 강해질수록 파고 분산이 커지는 구조가 드러납니다. **디자인 규칙:** 연속량은 다중 색상 대신 단일 색상의 명도로 인코딩합니다.

## 3장 · 분포 (통계 검정 + 시각 진단)

<div align="center"><img src="images/maritime/qq.png" width="62%" alt="우측 두꺼운 꼬리를 보여주는 파고 Q-Q 플롯"></div>

`test_normality`(Shapiro-Wilk $p \approx 0$)가 비정규성 여부만 알려주는 반면, `plot_qq`는 오른쪽 끝이 기준선 위로 벗어나는 두꺼운 우측 꼬리(극한 파고 구간)의 형태를 직접 보여줍니다.

## 4장 · 예측 가능성 (학습 곡선 진단)

<div align="center"><img src="images/maritime/learning_curve.png" width="70%" alt="일반화 격차를 보여주는 학습 곡선"></div>

`plot_learning_curve`는 풍속·거스트·파주기·기압 기반 파고 예측에서 검증 $R^2 = 0.34$, 훈련/검증 격차 `0.63`을 시각화합니다. $\pm 1\sigma$ 밴드를 함께 그려 현재 피처로는 분산이 과도함을 즉시 진단합니다. **디자인 규칙:** 불확실성 밴드는 반투명 채움으로, 두 시리즈 비교에는 반드시 범례를 표시합니다.

## 5장 · 우선순위와 기여도 (파레토 + 워터폴)

<div align="center"><img src="images/maritime/pareto.png" width="80%" alt="KMST 사고 유형 파레토 차트"></div>
<div align="center"><img src="images/maritime/waterfall.png" width="80%" alt="업무정지 처분 월수 워터폴 분해"></div>

`plot_pareto`는 상위 5개 유형(인명사상·충돌·화재폭발·좌초·접촉)이 전체 재결의 80%를 차지함을 이중축 없이 단일 % 축으로 보여줍니다. `plot_waterfall`은 총 201개월의 업무정지 처분 중 충돌(`+52`)과 인명사상(`+47`)이 절반을 차지함을 분해합니다. **디자인 규칙:** 막대 직접 라벨을 붙이고 증감(`+`/`-`)에는 팔레트 1·2번 색을 고정합니다.

## 6장 · 답이 숫자 하나일 때

<div align="center"><img src="images/maritime/stat_tile.png" width="40%" alt="최대 파고 8.18m 숫자 타일"></div>

`stat_tile`은 *"작년 최대 파고는?"*이라는 질문에 불필요한 축 대신 `8.18 m` 단일 수치 타일로 답합니다. **디자인 규칙:** 단일 수치로 충분한 질문에는 차트를 생략하는 것도 시각화 설계입니다.

## 재현 실행

```bash
# 최초 실행 시 부이 데이터 자동 다운로드 (~4MB)
python examples/maritime_case_study.py
```
