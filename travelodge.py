"""Mini Travelodge: place search -> hotel list -> room rates.

Three sources found by watching the Travelodge site in DevTools:
  1. /api/v2/places/autosuggestion?q=...   -> real JSON API (autocomplete)
  2. /search/results?location=...          -> hotel list inside the page's __NEXT_DATA__ script
  3. /hotels/<id>/<slug>-hotel?...         -> room rates inside rebaseObj.cardRates (parse_rates)
"""
from datetime import date
import json
import httpx

from travelodgeEgham import parse_rates, proxy

BASE = "https://www.travelodge.co.uk"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}


def _get(url, params=None):
    response = httpx.get(url, params=params, headers=HEADERS, timeout=30,
                         follow_redirects=True, proxy=proxy)
    if response.status_code != 200:
        raise ValueError(f"Travelodge returned status {response.status_code}")
    return response


def _uk(iso):
    return date.fromisoformat(iso).strftime("%d/%m/%Y")


def suggest_places(query):
    """Autocomplete: places and hotel names matching the text typed."""
    data = _get(f"{BASE}/api/v2/places/autosuggestion", params={"q": query}).json()
    return data["results"]          # [{"title", "type": "place"|"hotel", "hotelId"}]


def search_hotels(location, check_in, check_out, adults=2, children=0):
    """Hotels near a place, cheapest 'from' price each (first page, up to 10)."""
    url = (f"{BASE}/search/results?location={location}&lat=&long=&action=search&source=1"
           f"&checkIn={_uk(check_in)}&checkOut={_uk(check_out)}"
           f"&rooms[0][adults]={adults}&rooms[0][children]={children}")
    html = _get(url).text

    marker = '<script id="__NEXT_DATA__" type="application/json">'
    start = html.find(marker)
    if start == -1:
        raise ValueError("Hotel list not found on the search page")
    start += len(marker)
    data = json.loads(html[start:html.index("</script>", start)])
    search = data["props"]["pageProps"]["initialState"]["search"]

    hotels = []
    for h in search["results"]:
        price = h.get("price") or {}
        hotels.append({
            "id": h["id"],
            "code": h["code"],
            "name": h["name"],
            "distance_miles": h.get("distance"),
            "available": h.get("hasAvailability", False),
            "from_price": price.get("now"),
            "currency": price.get("currency"),
            "rating": (h.get("rating") or {}).get("averageRating"),
            "reviews": (h.get("rating") or {}).get("reviewCount"),
            "lat": h.get("lat"),
            "lng": h.get("lng"),
        })
    return {"location": location, "total_results": search.get("totalResults"),
            "hotels": hotels}


def fetch_hotel_rates(hotel_id, check_in, check_out, adults=2, children=0):
    """Every room and rate for one hotel. Same parser as the Egham scraper."""
    url = (f"{BASE}/hotels/{hotel_id}/hotel"
           f"?checkIn={_uk(check_in)}&checkOut={_uk(check_out)}"
           f"&rooms[0][adults]={adults}&rooms[0][children]={children}")
    html = _get(url).text
    marker = "rebaseObj.cardRates = "
    start = html.find(marker)
    if start == -1:
        raise ValueError("Price data not found (sold out, wrong dates, or blocked)")
    data, _ = json.JSONDecoder().raw_decode(html[start + len(marker):])
    return parse_rates(data, url)
