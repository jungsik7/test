"""
YES24 베스트셀러 데이터 수집기 (Scraper)

이 모듈은 YES24의 베스트셀러 페이지(IT/모바일 분야)로부터 데이터를 수집하여 CSV 파일로 저장합니다.
수집 과정에서 기존 데이터를 로드하고, 이어서 수집을 진행하며, 요청 간 랜덤 딜레이를 부여해 
대상 서버에 가해지는 트래픽 부하를 줄이도록 설계되었습니다.

주요 기능:
- 기존 수집 데이터 자동 감지 및 중복 없는 추가 수집(Append)
- 페이지별 요청 간 0.1초 ~ 0.5초 사이의 랜덤 지연(Delay) 시간 적용
- 더 이상 상품이 없는 마지막 페이지까지 자동 크롤링 진행 후 수집 중단
- 수집 데이터를 UTF-8-sig 인코딩 형식의 CSV 파일로 저장
"""

import os
import re
import random
import time
import pandas as pd
import requests
from bs4 import BeautifulSoup

def scrape_yes24_bestsellers_all():
    """
    YES24 IT/모바일 분야 베스트셀러 데이터를 1페이지부터 마지막 페이지까지 수집합니다.
    
    동작 과정:
    1. 기존 수집 결과 파일(yes24_bestsellers.csv)이 존재하면 로드하고 2페이지부터 수집을 개시합니다.
    2. 파일이 없거나 오류 발생 시 1페이지부터 새롭게 데이터를 수집합니다.
    3. 각 페이지마다 0.1초 ~ 0.5초 간 랜덤하게 대기한 후 HTTP GET 요청을 보냅니다.
    4. 응답 본문에서 상품 목록(li 요소)이 조회되지 않으면 수집을 안전하게 마칩니다.
    5. 상품 정보에서 순위, 상품번호, 구분, 상품명, 부제목, 특징, 저자, 출판사, 출판일, 
       할인율, 판매가, 정가, 포인트, 판매지수, 리뷰 건수, 평점, 상세 링크를 추출합니다.
    6. 수집된 데이터를 기존 데이터와 합친 후, 상품번호 기준으로 중복을 제외하고 파일에 저장합니다.
    """
    # YES24 IT/모바일 분야 베스트셀러 Contents API URL
    url = "https://www.yes24.com/product/category/BestSellerContents"
    
    # 데이터가 저장될 디렉토리 및 CSV 경로 설정 (상대경로 기준)
    output_dir = os.path.join("yes24", "data")
    output_path = os.path.join(output_dir, "yes24_bestsellers.csv")
    
    # 기존 데이터 확인 및 크롤링 시작 페이지 결정
    existing_df = None
    start_page = 1
    
    
    if os.path.exists(output_path):
        try:
            existing_df = pd.read_csv(output_path, encoding="utf-8-sig")
            print(f"[정보] 기존 CSV 파일에서 {len(existing_df)}개의 데이터를 로드했습니다.")
            # 1페이지 데이터가 이미 있다면, 2페이지부터 수집 진행
            start_page = 2
        except Exception as e:
            print(f"[경고] 기존 CSV 파일 읽기 실패: {e}. 1페이지부터 새로 수집을 시작합니다.")
            existing_df = None
            start_page = 1
            
    # HTTP 요청에 사용할 헤더 설정
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
        "Referer": "https://www.yes24.com/product/category/bestseller?categoryNumber=001001003&pageNumber=1&pageSize=24"
    }
    
    # API 요청을 위한 쿼리 파라미터 (IT/모바일 카테고리 고정)
    params = {
        "categoryNumber": "001001003",
        "sumGb": "06",
        "sex": "A",
        "age": "255",
        "goodsTp": "0",
        "addOptionTp": "0",
        "excludeTp": "2",
        "pageSize": "24",
        "goodsStatGb": "06",
        "eBookTp": "0",
        "bestType": "YES24_BESTSELLER",
        "type": "",
        "saleYear": "0",
        "saleMonth": "0",
        "weekNo": "0",
        "saleDts": "",
        "viewMode": "",
        "freeYn": ""
    }
    
    books = []
    page = start_page
    
    # 마지막 페이지까지 반복 크롤링
    while True:
        params["pageNumber"] = str(page)
        # HTTP 헤더의 Referer 주소를 현재 수집 페이지 번호에 맞게 가변적으로 갱신
        headers["Referer"] = f"https://www.yes24.com/product/category/bestseller?categoryNumber=001001003&pageNumber={page}&pageSize=24"
        
        # 0.1초 ~ 0.5초 사이의 랜덤 대기 적용 (서버 부하 분산 및 차단 회피용)
        delay = random.uniform(0.1, 0.5)
        print(f"[진행] {page}페이지 요청 준비 중... ({delay:.2f}초 대기)")
        time.sleep(delay)
        
        # HTTP GET 요청 수행
        response = requests.get(url, params=params, headers=headers)
        if response.status_code != 200:
            print(f"[오류] 요청 중 오류 발생: HTTP {response.status_code}. 데이터 수집을 조기 종료합니다.")
            break
            
        soup = BeautifulSoup(response.text, "lxml")
        li_elements = soup.select("li")
        
        page_books = []
        for li in li_elements:
            # 상품 고유 번호 추출 (해당 속성이 없으면 도서 상품이 아니므로 패스)
            goods_no = li.get("data-goods-no")
            if not goods_no:
                continue
                
            # 1. 순위 추출
            rank_elem = li.select_one("em.ico.rank")
            rank = rank_elem.text.strip() if rank_elem else ""
            
            # 2. 구분 (예: [도서], [eBook])
            gd_res_elem = li.select_one("span.gd_res")
            gd_res = gd_res_elem.text.strip() if gd_res_elem else ""
            
            # 3. 상품명 (도서 제목)
            gd_name_elem = li.select_one("a.gd_name")
            title = gd_name_elem.text.strip() if gd_name_elem else ""
            
            # 4. 상세페이지 링크 (호스트명 결합)
            link = ""
            if gd_name_elem and gd_name_elem.get("href"):
                href = gd_name_elem.get("href")
                link = f"https://www.yes24.com{href}"
                
            # 5. 부제목
            gd_name_e_elem = li.select_one("span.gd_nameE")
            subtitle = gd_name_e_elem.text.strip() if gd_name_e_elem else ""
            
            # 6. 특징 (도서 특이사항 목록을 쉼표로 결합)
            features = []
            feature_elems = li.select("span.gd_feature span.feature")
            for fe in feature_elems:
                features.append(fe.text.strip())
            features_str = ", ".join(features) if features else ""
            
            # 7. 저자 (뒤에 붙는 ' 저' 접미사 제거)
            auth_elem = li.select_one("span.info_auth")
            author = auth_elem.text.strip().replace(" 저", "") if auth_elem else ""
            
            # 8. 출판사
            pub_elem = li.select_one("span.info_pub")
            publisher = pub_elem.text.strip() if pub_elem else ""
            
            # 9. 출판일
            date_elem = li.select_one("span.info_date")
            pub_date = date_elem.text.strip() if date_elem else ""
            
            # 10. 할인율
            discount_elem = li.select_one("span.txt_sale em.num")
            discount_rate = discount_elem.text.strip() + "%" if discount_elem else ""
            
            # 11. 판매가 (할인 적용 가격)
            sale_price_elem = li.select_one("strong.txt_num em.yes_b")
            sale_price = sale_price_elem.text.strip() if sale_price_elem else ""
            
            # 12. 정가 (할인 전 원래 가격)
            original_price_elem = li.select_one("span.txt_num.dash em.yes_m")
            original_price = original_price_elem.text.strip() if original_price_elem else ""
            
            # 13. 포인트 적립 정보
            point_elem = li.select_one("span.yPoint")
            point = ""
            if point_elem:
                point_text = point_elem.text.strip()
                point = point_text.replace("포인트적립", "").strip()
                
            # 14. 판매지수
            sale_num_elem = li.select_one("span.saleNum")
            sale_index = ""
            if sale_num_elem:
                sale_index = sale_num_elem.text.strip().replace("판매지수", "").strip()
                
            # 15. 회원리뷰 건수
            review_count_elem = li.select_one("span.rating_rvCount em.txC_blue")
            review_count = review_count_elem.text.strip() if review_count_elem else "0"
            
            # 16. 리뷰 총점 평점
            rating_elem = li.select_one("span.rating_grade em.yes_b")
            rating = rating_elem.text.strip() if rating_elem else "0.0"
            
            # 단일 도서 정보를 딕셔너리로 취합
            book_info = {
                "순위": rank,
                "상품번호": goods_no,
                "구분": gd_res,
                "상품명": title,
                "부제목": subtitle,
                "특징": features_str,
                "저자": author,
                "출판사": publisher,
                "출판일": pub_date,
                "할인율": discount_rate,
                "판매가": sale_price,
                "정가": original_price,
                "포인트": point,
                "판매지수": sale_index,
                "리뷰건수": review_count,
                "리뷰평점": rating,
                "상세페이지링크": link
            }
            page_books.append(book_info)
            
        # 해당 페이지에서 상품이 한 건도 발견되지 않으면 마지막 페이지를 초과한 것으로 인지
        if not page_books:
            print(f"[완료] {page}페이지에서 수집할 상품을 찾지 못했습니다. 수집을 마칩니다.")
            break
            
        print(f"[성공] {page}페이지 수집 완료: {len(page_books)}개 상품 수집")
        books.extend(page_books)
        page += 1

    # 새롭게 수집된 데이터가 있으면 파일에 최종 결합 및 중복제거 저장 진행
    if books:
        new_df = pd.DataFrame(books)
        if existing_df is not None:
            # 기존 데이터와 새롭게 크롤링한 데이터를 병합
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
            # 동일한 '상품번호'를 가진 책이 있을 경우 첫 번째 데이터만 남기고 중복 제거
            combined_df.drop_duplicates(subset=["상품번호"], keep="first", inplace=True)
        else:
            combined_df = new_df
            
        # 출력 디렉토리 재확인 후 CSV 저장
        os.makedirs(output_dir, exist_ok=True)
        combined_df.to_csv(output_path, index=False, encoding="utf-8-sig")
        print(f"[결과] 수집 최종 완료! 파일 경로: {output_path}")
        print(f"[결과] 중복 제거 후 누적 저장된 상품 수: {len(combined_df)}")
    else:
        print("[완료] 새로 수집된 데이터가 존재하지 않습니다.")

if __name__ == "__main__":
    scrape_yes24_bestsellers_all()
