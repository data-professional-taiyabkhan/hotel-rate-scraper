# Hotel rate scraper (Travelodge example)

A small learning project: fetch a hotel's nightly room rates with plain Python, and run it in Docker.

## What I found
- Travelodge's hotel page carries the room rates inside the page itself, as JSON in a script tag (`rebaseObj.cardRates = {...}`), not in a separate API call. I found it by searching the Network tab in Chrome DevTools for a price shown on the page.
- The check-in and check-out dates are in the URL, so a lookup is: build the URL, fetch the page with httpx (with a browser User-Agent), cut out the JSON, parse it.
- No browser automation (Selenium or Playwright) is needed for this site.

## Run it locally
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python travelodge.py
```

## Run it with Docker
```
docker build -t travelodge-scraper .
docker run --rm travelodge-scraper
```
Expected output: `status: 200`, `found prices: True`, `saved travelodge.json`.

## Next steps
- Print each night's date and price from the JSON.
- Add retries with backoff, and validate the prices (amount above 0, currency present, check-out after check-in).
