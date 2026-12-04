import httpx
import json

url = ("https://www.travelodge.co.uk/hotels/588/Egham-hotel"
       "?checkIn=08/12/2026&checkOut=11/12/2026"
       "&rooms[0][adults]=1&rooms[0][children]=0")

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}
response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True)
print("status:", response.status_code)

html = response.text
marker = "rebaseObj.cardRates = "
start = html.find(marker)
print("found prices:", start != -1)

data, _ = json.JSONDecoder().raw_decode(html[start + len(marker):])

with open("travelodge.json", "w") as f:
    json.dump(data, f, indent=2)
print("saved travelodge.json")