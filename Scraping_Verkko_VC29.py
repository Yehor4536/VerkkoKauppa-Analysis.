import pandas as pd
import os
import time
import random
import requests
from bs4 import BeautifulSoup
import json

print("Step 1")
url = "https://www.verkkokauppa.com/fi/search?query=tietokoneet"
api_url = "https://search.service.verkkokauppa.com/fi/api/v1/product-search?page%5Bnumber%5D=1&page%5Bsize%5D=24&sort=-score&filter%5Bq%5D=tietokoneet&sessionId=64b0df9d-8498-4327-afb7-e13f29ffc431&private=true&include=campaigns%2Ccategory%2CsalesCategories.parent%2Cbrand%2Cfacets"

headers = {
    "Accept": "*/*",  
    "Accept-Language": "ru,en;q=0.9,fi;q=0.8,en-GB;q=0.7,en-US;q=0.6", 
    "User-Agent": "Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Edg/159.0.0.0 Mobile Safari/537.36"
}

#response = requests.get(url, headers=headers, timeout=10)
response = requests.get(api_url, headers=headers, timeout=10)

#print("RESPONSE STATUS: ", response.status_code)
#print("CONTENT TYPE: ", response.headers.get("Content-Type"))
#print("LENGTH: ", len(response.text))
#print("URL: ", response.url)
#print(response.text[:500])

print("Step 2")
#soup = BeautifulSoup(response.text, "html.parser")
if response.status_code == 200: 
    data = response.json()

    products = data["data"]

    print("FOUND: ", len(products))
else: 
    print("ERROR: ", response.status_code)

print("PRODUCT")
for product in products[:1]:
    print(product)

print("Step 3")
all_products = []
query = "tietokoneet"

for page in range(1, 50):
    print(f"Page number: {page}...")
    current_url = api_url.replace("page%5Bnumber%5D=1", f"page%5Bnumber%5D={page}")
    current_url = current_url.replace("tietokoneet", query)
    response = requests.get(current_url, headers=headers, timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        products = data.get("data", [])

        if not products:
            print("No products...")
            break

        all_products.extend(products)
    else:
        print(f"Error on page: {page}, Status: {response.status_code}")

    time.sleep(random.uniform(1.0, 3.0))

print("Step 4")
parsed_data = []

for item in all_products: 
    attrs = item.get("attributes", {})

    price_info = attrs.get("price", {})
    rating_info = attrs.get("rating", {})
    name = attrs.get("name")
    href = attrs.get("href")

    current_price = price_info.get("current")
    original_price = price_info.get("original")

    link = f"https://www.verkkokauppa.com{href}" if href else None

    discount_x = price_info.get("discount", {})
    discount = bool(discount_x)

    availability = attrs.get("active") and (attrs.get("visible") == 1)

    rating = rating_info.get("averageOverallRating")
    rating_count = rating_info.get("reviewCount")

    id = item.get("id")

    ribbons = attrs.get("ribbons", [])
    condition = "Used" if "Käytetty" in str(name) or "Käytetty" in str(ribbons) else "New"

    row = {
        "name": name, 
        "id": id, 
        "original_price": current_price, 
        "old_price": original_price, 
        "discount": discount, 
        "rating": rating, 
        "rating_count": rating_count, 
        "condition": condition, 
        "link": link, 
        "availability": availability
    }
    parsed_data.append(row)

print("PARSED DATA")
print(parsed_data[0])

print("Step 5")
df = pd.DataFrame(parsed_data)
df.drop_duplicates()

print("DUPLICATED: ", df.duplicated().sum())
print("ISNA: ", df.isna().sum())

print("Step 6")
df.to_csv(r"C:\Users\egorg\Verkko.csv", index=False, encoding="utf-8-sig")

path = r"C:\Users\egorg\Verkko.csv"
check = pd.read_csv(path)

print("DUPLICAS: ", check.duplicated().sum())
print("SAVED: ", len(check))
print(check.head(1))
print("-------------------------------------------------------------")