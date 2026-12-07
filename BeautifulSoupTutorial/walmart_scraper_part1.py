from bs4 import BeautifulSoup
import requests
import json
from dotenv import load_dotenv
import os

load_dotenv()



host = os.getenv("BRD_HOST")
port = int(os.getenv("BRD_PORT"))
username = os.getenv("BRD_USERNAME")
password = os.getenv("BRD_PASSWORD")

proxy_url = f"http://{username}:{password}@{host}:{port}"

proxies = {
    "http": proxy_url,
    "https": proxy_url,
}

HEADERS = {
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "en-US,en;q=0.9",       
    "User-Agent": "Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Mobile Safari/537.36"
}


def get_product_links(query, page_number=1):
    product_links = []
    search_url = f"https://www.walmart.com/search?q={query}&page={page_number}"
    response = requests.get(search_url, headers=HEADERS)

    soup = BeautifulSoup(response.text, "html.parser")

    links = soup.find_all("a", href=True)

    for link in links:
        if "/ip/" in link['href']:
            if "https" in link['href']:
                product_links.append(link['href'])
            else:
                product_links.append("https://www.walmart.com" + link['href'])
    return product_links


def extract_product_info(product_url):
    response = requests.get(product_url, headers=HEADERS)


    soup = BeautifulSoup(response.text, "html.parser")
    script_tag = soup.find("script", id="__NEXT_DATA__")


    data = json.loads(script_tag.string)
    initial_data = data['props']['pageProps']['initialData']['data']
    product_data = initial_data['product']
    reviews_data = initial_data.get("reviews",{})

    product_info = {
        "price": product_data['priceInfo']['currentPrice']['price'],
        "review_count": reviews_data.get('reviewCount', 0),
        "item_id": product_data['usItemId'],
        "avg_rating": reviews_data.get('averageOverallRating', 0),
        "product_name": product_data['name'],
        "brand_name": product_data.get('brand', ""),
        "availability":product_data['availabilityStatus'],
        "image_url": product_data['imageInfo']['thumbnailUrl'],
        "short_description": product_data.get('shortDescription', "")
    }


    return product_info

def main():
    BASE_URL = "https://www.walmart.com"
    OUTPUT_FILE = "BeautifulSoupTutorial\products.jsonl"
    unique_links = []
    search_queries = ["toys","robots","electronics","books","monitors","laptops","headphones","smartphones","tablets","gaming consoles"]
    with open(OUTPUT_FILE, "w") as file:
        for query in search_queries:
            page_number = 1
            while True:
                product_links = get_product_links(query, page_number)
                if not product_links or page_number > 99:  
                    break


                for link in product_links:
                    if link in unique_links:
                        continue
                    unique_links.append(link)
                    try:
                        product_info = extract_product_info(link)
                        if product_info:
                            file.write(json.dumps(product_info) + "\n")
                    except Exception as e:
                        print(f"Failed to extract product info for {link}")
                page_number += 1
                print(f"Processed query {query}, and page {page_number}...")
if __name__ == "__main__":
    main()