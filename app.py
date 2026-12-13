
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from travelodgeEgham import fetch_prices
from travelodge import suggest_places, search_hotels, fetch_hotel_rates
from cache import cached


app = FastAPI(title="Mini Travelodge rate API")


def check_dates(check_in: date, check_out: date):
    if check_out <= check_in:
        raise HTTPException(status_code=400, detail="check_out must be after check_in")


def run(key, compute):
    """Cache through Redis; turn scraper failures into a clear 502."""
    try:
        value, hit = cached(key, compute)
    except ValueError as error:
        raise HTTPException(status_code=502, detail=str(error))
    return {**value, "cache": "hit" if hit else "miss"} if isinstance(value, dict) else value


@app.get("/", response_class=HTMLResponse)
def home():
    return Path("index.html").read_text(encoding="utf-8")


@app.get("/rates")
def rates(check_in: date, check_out: date, adults: int = 2, children: int = 0):
    """Original Egham-only endpoint (kept so the link in the email still works)."""
    check_dates(check_in, check_out)
    key = f"rates:588:{check_in}:{check_out}:{adults}:{children}"
    return run(key, lambda: fetch_prices(check_in.isoformat(), check_out.isoformat(), adults, children))


@app.get("/places")
def places(q: str):
    """Autocomplete for the search box."""
    if len(q.strip()) < 2:
        return {"results": []}
    return run(f"places:{q.strip().lower()}", lambda: {"results": suggest_places(q.strip())})


@app.get("/hotels")
def hotels(location: str, check_in: date, check_out: date, adults: int = 2, children: int = 0):
    """Hotels near a place with their cheapest price."""
    check_dates(check_in, check_out)
    key = f"hotels:{location.lower()}:{check_in}:{check_out}:{adults}:{children}"
    return run(key, lambda: search_hotels(location, check_in.isoformat(), check_out.isoformat(), adults, children))


@app.get("/hotels/{hotel_id}/rates")
def hotel_rates(hotel_id: int, check_in: date, check_out: date, adults: int = 2, children: int = 0):
    """Every room and rate for one hotel."""
    check_dates(check_in, check_out)
    key = f"rates:{hotel_id}:{check_in}:{check_out}:{adults}:{children}"
    return run(key, lambda: fetch_hotel_rates(hotel_id, check_in.isoformat(), check_out.isoformat(), adults, children))
