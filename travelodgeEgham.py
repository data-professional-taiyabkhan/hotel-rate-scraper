from datetime import date, datetime, timezone
import re
import httpx
import json
import os
from dotenv import load_dotenv

load_dotenv()

proxy = (f"http://{os.getenv('BRD_USERNAME')}:{os.getenv('BRD_PASSWORD')}"
         f"@{os.getenv('BRD_HOST')}:{os.getenv('BRD_PORT')}")

def clean_text(text):
    return re.sub(r'<[^>]+>', '', text).strip()


def parse_rates(data, source_url):
    hotel = data["hotel"]
    info = hotel["hotelInfo"]

    result = {
        "hotel": {
            "code": info["code"],
            "name": info["title"],
            "postcode": info["address"]["postal_code"],
            "phone": info["telephone"],
            "review_count": info["review"]["count"],
        },
        "stay": {
            "check_in": hotel["arrivalDate"],
            "check_out": hotel["departureDate"],
            "nights": hotel["nights"],
            "currency": hotel["currency"],
        },
        "rooms": [],
        "source_url": source_url,
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    for room in hotel["rooms"]:                      # every room offered
        room_entry = {"guests": room["roomGuests"], "options": []}

        for room_type in room["roomType"]:           # every room type offered
            for rate in room_type["rates"]:          # every rate: Lowest, Semi-Flex, Flexible
                nightly = [
                    {"date": night["date"], "price": night["price"]["amount"]}
                    for night in rate["rateBreakdown"]
                ]
                total = float(rate["price"]["value"])

                # Check the nightly prices add up to the total
                if round(sum(n["price"] for n in nightly), 2) != round(total, 2):
                    raise ValueError(f"Nightly prices don't add up to the total for {rate['name']}")

                room_entry["options"].append({
                    "room_name": clean_text(room_type["name"]),
                    "room_code": room_type["roomCode"],
                    "rate_name": rate["name"],
                    "plan_code": rate["price"]["attributes"]["data-rate-plan-code"],
                    "policy": clean_text(rate["intro"]),
                    "total": total,
                    "rooms_left": int(rate["availability"]),
                    "nightly": nightly,
                })

        result["rooms"].append(room_entry)

    return result



def fetch_prices(check_in, check_out, adults=2, children=0,rooms=1):
    result = {}
    
    to_uk = lambda iso: date.fromisoformat(iso).strftime("%d/%m/%Y")
    check_in = to_uk(check_in)
    check_out = to_uk(check_out)
    url = (f"https://www.travelodge.co.uk/hotels/588/Egham-hotel"
           f"?checkIn={check_in}&checkOut={check_out}"
           f"&rooms[0][adults]={adults}&rooms[0][children]={children}")

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}
    response = httpx.get(url, headers=headers, timeout=30, follow_redirects=True,proxy=proxy)

    if response.status_code != 200:
        raise ValueError(f"Failed to fetch prices, status code: {response.status_code}")


    html = response.text
    marker = "rebaseObj.cardRates = "
    start = html.find(marker)

    if start == -1:
        raise ValueError("Price data not found on the page (sold out, wrong dates, or blocked)")
    
    data, _ = json.JSONDecoder().raw_decode(html[start + len(marker):])


    return parse_rates(data, url)