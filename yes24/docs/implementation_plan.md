# YES24 베스트셀러 데이터 EDA 계획서

`yes24/data/yes24_bestsellers.csv` 데이터셋을 분석하여 도서 판매 트렌드, 가격 책정 방식, 리뷰 및 평점 분포 등을 탐색하는 EDA(탐색적 데이터 분석)를 수행합니다.

## User Review Required

분석 수행을 위해 시각화 패키지(`matplotlib`, `seaborn`)가 필요합니다. `pyproject.toml`에 해당 패키지를 추가하고 가상환경에 설치한 후 진행할 예정입니다.

## Open Questions

- 특별히 집중해서 탐색하고자 하는 데이터(예: 특정 출판사, 특정 저자, 혹은 출판 시기 등)나 시각화 시 요구사항이 있으신가요?

## Proposed Changes

### 패키지 의존성 추가
분석 및 시각화를 위해 필요한 파이썬 패키지를 `pyproject.toml`에 추가합니다.
- `matplotlib` (시각화용)
- `seaborn` (고급 시각화용)

#### [MODIFY] [pyproject.toml](../../pyproject.toml)

---

### 분석용 소스 코드 작성
EDA를 수행하는 스크립트 코드를 `yes24/src` 폴더에 생성합니다.

#### [NEW] [eda_analysis.py](../src/eda_analysis.py)
이 스크립트는 다음 작업을 순차적으로 수행합니다:
1. **데이터 전처리(Preprocessing)**:
   - 숫자형 데이터에서 쉼표(`,`) 및 단위('원', '%')를 제거하고 numeric 타입으로 변환 (판매가, 정가, 포인트, 판매지수, 할인율, 리뷰건수, 리뷰평점).
   - '출판일' 컬럼의 한글 날짜 형식('2026년 06월')을 연도(Year)와 월(Month)로 분리 파싱.
   - 결측치 파악 및 처리.
2. **기술 통계 분석**:
   - 수치형 데이터의 평균, 중앙값, 분산 등 요약 통계량 산출.
   - 명목형 데이터(출판사, 저자 등)의 빈도수 분석.
3. **상관 분석**:
   - 판매지수, 가격, 할인율, 리뷰평점, 리뷰건수 간의 상관관계 계산.
4. **시각화 그래프 생성**:
   - 판매지수 TOP 10 도서 분석 바 차트
   - 리뷰 평점 및 리뷰 건수의 분포도 (Histogram / KDE)
   - 출판사별 등록 도서 수 및 평균 판매지수 (Bar chart)
   - 연도 및 월별 도서 출판 수 트렌드 (Line chart)
   - 변수 간 상관관계 히트맵 (Heatmap)
   - 시각화 이미지는 `yes24/images/` 폴더에 저장합니다.
5. **결과 문서 작성**:
   - 분석 결과 및 시각화 자료를 요약한 보고서를 `yes24/docs/eda_report.md`에 저장합니다.

---

### 분석 보고서 작성
상기 코드 실행을 통해 파악한 분석 결과와 시각화 이미지를 통합한 Markdown 보고서를 생성합니다.

#### [NEW] [eda_report.md](./eda_report.md)

---

## Verification Plan

### Automated Tests
- 없음 (데이터 분석용 스크립트 실행 검증)

### Manual Verification
- `uv run python yes24/src/eda_analysis.py` 스크립트를 실행하여 데이터 파싱 에러 유무 확인.
- `yes24/images/` 내부에 시각화 그래프 이미지(PNG 파일 등)가 올바르게 생성되었는지 확인.
- `yes24/docs/eda_report.md` 파일에 분석 내용과 그래프 링크가 정상적으로 출력되는지 확인.
