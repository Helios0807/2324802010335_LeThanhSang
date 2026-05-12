import requests
import pandas as pd
import time

def get_product_detail(product_id):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
    }
    url = f"https://tiki.vn/api/v2/products/{product_id}"
    try:
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {}

def crawl_tiki_books(keyword, limit=30):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Referer': 'https://tiki.vn/',
    }

    base_url = "https://tiki.vn/api/v2/products"
    params = {
        'limit': limit,
        'q': keyword
    }

    try:
        response = requests.get(base_url, headers=headers, params=params, timeout=10)
        if response.status_code != 200:
            return None

        data = response.json().get('data', [])
        books = []

        for item in data:
            product_id = item.get('id')
            # To get author and publisher, we often need the detail API
            # But let's see if we can get it from the name if it's there or just use the detail API for a few
            # To avoid slow crawling, we only fetch details if necessary or for all if limit is small (30)

            detail = get_product_detail(product_id)

            authors = detail.get('authors', [])
            author_name = authors[0].get('name') if authors else 'N/A'
            publisher = detail.get('publisher_v2', {}).get('name') or detail.get('brands', [{}])[0].get('name') or 'N/A'

            book = {
                'Tên sách': item.get('name'),
                'Tác giả': author_name,
                'Giá tiền': item.get('price'),
                'Đánh giá': item.get('rating_average'),
                'Số lượng bán': item.get('quantity_sold', {}).get('value', 0) if isinstance(item.get('quantity_sold'), dict) else item.get('all_time_quantity_sold', 0),
                'Nhà xuất bản': publisher
            }
            books.append(book)
            time.sleep(0.1) # Be nice to the API

        return pd.DataFrame(books)
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    df = crawl_tiki_books("sách kinh tế", limit=3)
    if df is not None:
        print(df.to_string())
