# EDA 작업 검증 완료 보고서 (Walkthrough)

YES24 베스트셀러 데이터에 대한 EDA 작업을 완료하고, 이를 성공적으로 검증하였습니다.

---

## 1. 수행 완료한 작업

- **의존성 패키지 추가**:
  - `pyproject.toml`에 시각화 라이브러리인 `matplotlib`과 `seaborn`을 추가 및 설치하였습니다.
- **분석 코드 구현 ([eda_analysis.py](../src/eda_analysis.py))**:
  - 한글 데이터 정제(쉼표 제거, 타입 변환) 및 한글 폰트(`Malgun Gothic`) 설정을 통한 차트 깨짐 방지를 구현하였습니다.
  - 데이터 요약 통계 산출, 피어슨 상관계수 히트맵 도출, 최근 3개년 출판 추이 분석 로직을 작성하였습니다.
- **보고서 자동 생성**:
  - 분석한 기술 통계 표와 인사이트를 취합하여 Markdown 형식의 보고서인 [eda_report.md](./eda_report.md)를 생성하도록 하였습니다.

---

## 2. 검증 (Verification) 결과

### A. 스크립트 실행 검증
아래 명령어를 사용하여 스크립트를 정상적으로 실행하고 에러 없이 완료됨을 확인하였습니다:
```bash
uv run python yes24/src/eda_analysis.py
```
실행 결과, 데이터 정제와 분석이 성공적으로 처리되었으며 시각화 파일들이 `yes24/images/` 폴더 내에 저장되었습니다.

### B. 생성된 산출물 확인

1. **시각화 이미지 (yes24/images/)**:
   - `top10_bestsellers.png` (판매지수 TOP 10 바 차트)
   - `rating_review_distribution.png` (리뷰 평점 및 건수 분포)
   - `publisher_analysis.png` (출판사별 등록 수 & 평균 판매지수)
   - `monthly_trend.png` (최근 3개년 월별 출판 추이)
   - `correlation_heatmap.png` (수치 변수 간 상관관계 히트맵)
2. **분석 보고서**:
   - [eda_report.md](./eda_report.md) 파일 내에 표 형식의 기술 통계량과 분석 내용이 한글 깨짐 없이 정상적으로 렌더링된 것을 확인하였습니다.
