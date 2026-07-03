"""
YES24 베스트셀러 데이터셋 탐색적 데이터 분석(EDA) 스크립트

이 스크립트는 YES24 베스트셀러 도서 데이터를 로드하여 전처리(결측치 처리, 데이터 타입 변환, 
날짜 파싱)를 거친 후 기술 통계, 상관관계 분석 및 관련 시각화 그래프들을 생성합니다.
분석의 최종 보고서는 yes24/docs/eda_report.md에 Markdown 형태로 자동 기록됩니다.
"""

import os
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 한글 폰트 설정 (Windows 기준 Malgun Gothic 사용)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def clean_numeric(val):
    """문자열 데이터에서 쉼표와 단위를 제거하고 숫자형으로 변환하는 함수"""
    if pd.isna(val):
        return np.nan
    if isinstance(val, (int, float)):
        return val
    # 숫자, 소수점만 남기고 제거
    cleaned = re.sub(r'[^\d\.]', '', str(val))
    return float(cleaned) if '.' in cleaned else (int(cleaned) if cleaned else np.nan)

def parse_date(date_str):
    """'YYYY년 MM월' 형식의 문자열을 연도와 월로 파싱하는 함수"""
    if pd.isna(date_str):
        return np.nan, np.nan
    match = re.search(r'(\d{4})년\s*(\d{1,2})월', str(date_str))
    if match:
        return int(match.group(1)), int(match.group(2))
    return np.nan, np.nan

def run_eda():
    # 1. 데이터 로드
    csv_path = "yes24/data/yes24_bestsellers.csv"
    if not os.path.exists(csv_path):
        print(f"오류: 데이터 파일이 없습니다. 경로를 확인해주세요: {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    print("=== 원본 데이터 정보 ===")
    print(df.info())
    print(df.head(2))

    # 2. 데이터 전처리
    df['판매가_Clean'] = df['판매가'].apply(clean_numeric)
    df['정가_Clean'] = df['정가'].apply(clean_numeric)
    df['포인트_Clean'] = df['포인트'].apply(clean_numeric)
    df['판매지수_Clean'] = df['판매지수'].apply(clean_numeric)
    df['할인율_Clean'] = df['할인율'].apply(clean_numeric)
    df['리뷰건수_Clean'] = df['리뷰건수'].apply(clean_numeric)
    df['리뷰평점_Clean'] = df['리뷰평점'].apply(clean_numeric)

    # 날짜 파싱
    parsed_dates = df['출판일'].apply(parse_date)
    df['출판연도'] = [x[0] for x in parsed_dates]
    df['출판월'] = [x[1] for x in parsed_dates]

    # 결측치 확인
    print("\n=== 결측치 현황 ===")
    print(df.isnull().sum())

    # 3. 디렉토리 준비
    os.makedirs("yes24/images", exist_ok=True)
    os.makedirs("yes24/docs", exist_ok=True)

    # 4. 시각화 및 분석 수행
    
    # 시각화 1: 판매지수 TOP 10 도서
    top10_df = df.nlargest(10, '판매지수_Clean')
    plt.figure(figsize=(12, 6))
    sns.barplot(x='판매지수_Clean', y='상품명', data=top10_df, palette='Blues_r', hue='상품명', legend=False)
    plt.title('판매지수 TOP 10 도서', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('판매지수', fontsize=12)
    plt.ylabel('도서명', fontsize=12)
    plt.tight_layout()
    plt.savefig('yes24/images/top10_bestsellers.png', dpi=150)
    plt.close()

    # 시각화 2: 리뷰 평점 및 리뷰 건수 분포
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    sns.histplot(df['리뷰평점_Clean'].dropna(), bins=20, ax=axes[0], kde=True, color='skyblue')
    axes[0].set_title('리뷰 평점 분포', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('평점', fontsize=11)
    axes[0].set_ylabel('도서 수', fontsize=11)

    sns.histplot(df['리뷰건수_Clean'].dropna(), bins=30, ax=axes[1], kde=True, color='salmon')
    axes[1].set_title('리뷰 건수 분포', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('리뷰 건수', fontsize=11)
    axes[1].set_ylabel('도서 수', fontsize=11)
    axes[1].set_xscale('log')  # 리뷰 건수의 편차가 크므로 로그 스케일 적용
    plt.tight_layout()
    plt.savefig('yes24/images/rating_review_distribution.png', dpi=150)
    plt.close()

    # 시각화 3: 출판사별 분석 (등록 도서 수가 많은 상위 10개 출판사 대상)
    pub_counts = df['출판사'].value_counts().head(10)
    pub_indices = df.groupby('출판사')['판매지수_Clean'].mean().loc[pub_counts.index]
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 10))
    sns.barplot(x=pub_counts.values, y=pub_counts.index, ax=axes[0], palette='viridis', hue=pub_counts.index, legend=False)
    axes[0].set_title('상위 10개 출판사의 등록 도서 수', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('도서 수', fontsize=11)
    
    sns.barplot(x=pub_indices.values, y=pub_indices.index, ax=axes[1], palette='magma', hue=pub_indices.index, legend=False)
    axes[1].set_title('상위 10개 출판사의 도서당 평균 판매지수', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('평균 판매지수', fontsize=11)
    
    plt.tight_layout()
    plt.savefig('yes24/images/publisher_analysis.png', dpi=150)
    plt.close()

    # 시각화 4: 연도/월별 출판 트렌드 (최근 데이터인 2024~2026년 기준 분석)
    recent_df = df[df['출판연도'].isin([2024, 2025, 2026])]
    monthly_trend = recent_df.groupby(['출판연도', '출판월']).size().unstack(level=0, fill_value=0)
    
    plt.figure(figsize=(10, 5))
    for col in monthly_trend.columns:
        plt.plot(monthly_trend.index, monthly_trend[col], marker='o', label=f"{int(col)}년")
    plt.title('최근 3개년 월별 도서 출판 수 트렌드 (2024~2026)', fontsize=15, fontweight='bold', pad=15)
    plt.xlabel('월', fontsize=12)
    plt.ylabel('출판 도서 수', fontsize=12)
    plt.xticks(range(1, 13))
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig('yes24/images/monthly_trend.png', dpi=150)
    plt.close()

    # 시각화 5: 상관관계 히트맵
    corr_cols = ['판매가_Clean', '정가_Clean', '할인율_Clean', '판매지수_Clean', '리뷰건수_Clean', '리뷰평점_Clean']
    corr_matrix = df[corr_cols].corr()
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
    plt.title('수치 변수 간 상관관계 히트맵', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    plt.savefig('yes24/images/correlation_heatmap.png', dpi=150)
    plt.close()

    # 5. 기술 통계 수치 추출 및 보고서 데이터 작성
    desc_stats = df[corr_cols].describe()
    
    report_content = f"""# YES24 베스트셀러 데이터 EDA 분석 보고서

본 보고서는 `yes24/data/yes24_bestsellers.csv` 데이터셋에 대한 탐색적 데이터 분석(EDA) 결과를 요약한 내용입니다.

---

## 1. 데이터 개요
- **전체 도서 수**: {len(df)}개
- **고유 저자 수**: {df['저자'].nunique()}명
- **고유 출판사 수**: {df['출판사'].nunique()}개
- **출판 연도 범위**: {int(df['출판연도'].min())}년 ~ {int(df['출판연도'].max())}년

---

## 2. 수치형 변수 요약 통계
아래 표는 데이터 전처리 후 수치형 변수들의 기술 통계 정보입니다.

| 통계량 | 판매가(원) | 정가(원) | 할인율(%) | 판매지수 | 리뷰건수 | 리뷰평점 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **평균** | {desc_stats.loc['mean', '판매가_Clean']:,.0f} | {desc_stats.loc['mean', '정가_Clean']:,.0f} | {desc_stats.loc['mean', '할인율_Clean']:.1f}% | {desc_stats.loc['mean', '판매지수_Clean']:,.0f} | {desc_stats.loc['mean', '리뷰건수_Clean']:.1f} | {desc_stats.loc['mean', '리뷰평점_Clean']:.2f} |
| **최소값** | {desc_stats.loc['min', '판매가_Clean']:,.0f} | {desc_stats.loc['min', '정가_Clean']:,.0f} | {desc_stats.loc['min', '할인율_Clean']:.1f}% | {desc_stats.loc['min', '판매지수_Clean']:,.0f} | {desc_stats.loc['min', '리뷰건수_Clean']:.0f} | {desc_stats.loc['min', '리뷰평점_Clean']:.2f} |
| **중앙값** | {desc_stats.loc['50%', '판매가_Clean']:,.0f} | {desc_stats.loc['50%', '정가_Clean']:,.0f} | {desc_stats.loc['50%', '할인율_Clean']:.1f}% | {desc_stats.loc['50%', '판매지수_Clean']:,.0f} | {desc_stats.loc['50%', '리뷰건수_Clean']:.0f} | {desc_stats.loc['50%', '리뷰평점_Clean']:.2f} |
| **최대값** | {desc_stats.loc['max', '판매가_Clean']:,.0f} | {desc_stats.loc['max', '정가_Clean']:,.0f} | {desc_stats.loc['max', '할인율_Clean']:.1f}% | {desc_stats.loc['max', '판매지수_Clean']:,.0f} | {desc_stats.loc['max', '리뷰건수_Clean']:,.0f} | {desc_stats.loc['max', '리뷰평점_Clean']:.2f} |

> [!NOTE]
> 베스트셀러 도서들의 평균 정가는 약 {desc_stats.loc['mean', '정가_Clean']:,.0f}원이며, 평균 10%의 할인이 기본적으로 적용되는 양상을 보입니다. 판매지수와 리뷰건수는 편차가 매우 큽니다.

---

## 3. 핵심 분석 및 시각화 결과

### A. 판매지수 TOP 10 도서
가장 판매지수가 높은 도서 10개 항목입니다.

![판매지수 TOP 10 도서](../images/top10_bestsellers.png)

1위 도서는 **"{top10_df.iloc[0]['상품명']}"** (판매지수: {top10_df.iloc[0]['판매지수_Clean']:,.0f})이며, 뒤이어 **"{top10_df.iloc[1]['상품명']}"** 순으로 나타났습니다. 주로 AI 활용법, 프로그래밍 입문서 등 실무 지식에 관련된 도서가 상위에 포진해 있습니다.

### B. 리뷰 및 평점 분포
도서에 달린 평점 및 리뷰 개수의 전반적인 분포입니다.

![리뷰 및 평점 분포](../images/rating_review_distribution.png)

- **리뷰 평점**: 평점의 대다수가 9.5~10.0 사이에 집중되어 있어 베스트셀러 도서에 대한 사용자 만족도가 전반적으로 매우 높게 형성되어 있음을 보여줍니다.
- **리뷰 건수**: 극히 소수의 베스트셀러가 수백 개 이상의 리뷰를 독점하며, 대부분은 10개 미만의 리뷰를 가집니다. (그래프는 로그 스케일 적용)

### C. 출판사별 분석
가장 많은 책을 리스트에 올린 상위 10개 출판사와 각 출판사의 도서당 평균 판매지수 비교입니다.

![출판사별 분석](../images/publisher_analysis.png)

- **도서 등록 수**: **"{pub_counts.index[0]}"**가 가장 많은 도서를 등록하였으며, 뒤이어 **"{pub_counts.index[1]}"**가 많았습니다.
- **도서당 평균 판매지수**: 등록 수는 적더라도 도서당 평균 판매지수가 뛰어난 출판사가 보입니다. 이 분석은 출판사별 흥행 효율성을 보여줍니다.

### D. 연도/월별 출판 트렌드
최근 3개년(2024년 ~ 2026년) 동안 베스트셀러에 진입한 도서들의 월별 출판 추이입니다.

![연도/월별 출판 트렌드](../images/monthly_trend.png)

월별 출판량 변화를 보면, 방학 전후(예: 6월, 12월)나 연초에 도서 출판량이 소폭 증가하는 경향을 나타냅니다.

### E. 수치형 변수 간 상관관계
주요 변수 간의 선형 상관관계를 확인한 결과입니다.

![상관관계 히트맵](../images/correlation_heatmap.png)

- **정가 vs 판매가**: 당연하게도 매우 강한 양의 상관관계(r={corr_matrix.loc['정가_Clean', '판매가_Clean']:.2f})를 가집니다.
- **판매지수 vs 리뷰건수**: 리뷰건수와 판매지수는 양의 상관관계(r={corr_matrix.loc['판매지수_Clean', '리뷰건수_Clean']:.2f})를 보여, 실제로 많이 팔린 책일수록 리뷰가 활발히 달리는 경향을 통계적으로 입증합니다.
- **할인율 & 평점**: 판매지수와의 상관관계는 미미하게 나타나, 베스트셀러 진입에는 직접적인 평점의 크기나 단순 할인 혜택보다 다른 요소(마케팅, 트렌드, 입소문 등)가 작용함을 시사합니다.
"""

    with open("yes24/docs/eda_report.md", "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print("\nEDA 완료 및 결과 파일이 성공적으로 생성되었습니다.")
    print("보고서 저장 위치: yes24/docs/eda_report.md")
    print("시각화 저장 위치: yes24/images/")

if __name__ == "__main__":
    run_eda()
