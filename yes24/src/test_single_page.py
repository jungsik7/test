"""
YES24 베스트셀러 1페이지 수집 테스트 스크립트

이 모듈은 YES24 베스트셀러 1페이지에서 데이터를 정상적으로 
파싱하고 수집하는지 검증하기 위한 임시 테스트 스크립트입니다.
"""
import os
import requests
import pandas as pd
from bs4 import BeautifulSoup

def test_scrape():
    url = "https://www.yes24.com/product/category/BestSellerContents"
    output_dir = os.path.join("yes24", "data")
    output_path = os.path.join(output_dir, "yes24_bestsellers_test.csv")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
        "Referer": "https://www.yes24.com/product/category/bestseller?categoryNumber=001001003&pageNumber=1&pageSize=24"
    }
    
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
        "freeYn": "",
        "pageNumber": "1"
    }
    
    print("[진행] 1페이지 요청 중...")
    response = requests.get(url, params=params, headers=headers)
    if response.status_code != 200:
        print(f"[오류] HTTP {response.status_code}")
        return
        
    soup = BeautifulSoup(response.text, "lxml")
    li_elements = soup.select("li")
    
    books = []
    for li in li_elements:
        goods_no = li.get("data-goods-no")
        if not goods_no:
            continue
            
        rank_elem = li.select_one("em.ico.rank")
        rank = rank_elem.text.strip() if rank_elem else ""
        
        gd_res_elem = li.select_one("span.gd_res")
        gd_res = gd_res_elem.text.strip() if gd_res_elem else ""
        
        gd_name_elem = li.select_one("a.gd_name")
        title = gd_name_elem.text.strip() if gd_name_elem else ""
        
        link = ""
        if gd_name_elem and gd_name_elem.get("href"):
            link = f"https://www.yes24.com{gd_name_elem.get('href')}"
            
        gd_name_e_elem = li.select_one("span.gd_nameE")
        subtitle = gd_name_e_elem.text.strip() if gd_name_e_elem else ""
        
        features = [fe.text.strip() for fe in li.select("span.gd_feature span.feature")]
        features_str = ", ".join(features) if features else ""
        
        auth_elem = li.select_one("span.info_auth")
        author = auth_elem.text.strip().replace(" 저", "") if auth_elem else ""
        
        pub_elem = li.select_one("span.info_pub")
        publisher = pub_elem.text.strip() if pub_elem else ""
        
        date_elem = li.select_one("span.info_date")
        pub_date = date_elem.text.strip() if date_elem else ""
        
        discount_elem = li.select_one("span.txt_sale em.num")
        discount_rate = discount_elem.text.strip() + "%" if discount_elem else ""
        
        sale_price_elem = li.select_one("strong.txt_num em.yes_b")
        sale_price = sale_price_elem.text.strip() if sale_price_elem else ""
        
        original_price_elem = li.select_one("span.txt_num.dash em.yes_m")
        original_price = original_price_elem.text.strip() if original_price_elem else ""
        
        point_elem = li.select_one("span.yPoint")
        point = point_elem.text.strip().replace("포인트적립", "").strip() if point_elem else ""
        
        sale_num_elem = li.select_one("span.saleNum")
        sale_index = sale_num_elem.text.strip().replace("판매지수", "").strip() if sale_num_elem else ""
        
        review_count_elem = li.select_one("span.rating_rvCount em.txC_blue")
        review_count = review_count_elem.text.strip() if review_count_elem else "0"
        
        rating_elem = li.select_one("span.rating_grade em.yes_b")
        rating = rating_elem.text.strip() if rating_elem else "0.0"
        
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
        books.append(book_info)
        
    if books:
        df = pd.DataFrame(books)
        os.makedirs(output_dir, exist_ok=True)
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        print(f"[결과] 테스트 수집 완료! 파일 경로: {output_path}")
        print(f"[결과] 수집된 상품 수: {len(df)}")
    else:
        print("[완료] 수집된 데이터가 없습니다.")

if __name__ == "__main__":
    test_scrape()
