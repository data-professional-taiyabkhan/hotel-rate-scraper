from datetime import date

from fastapi import FastAPI, HTTPException

from travelodgeEgham import fetch_prices

app = FastAPI(title="Travelodge Egham rate API")


@app.get("/")
def home():
    return {"message": "Open /docs, or try /rates?check_in=2026-12-13&check_out=2026-12-19&adults=2&children=1"}


@app.get("/rates")
def rates(check_in: date, check_out: date, adults: int = 2, children: int = 0):
    # FastAPI checks the dates are real YYYY-MM-DD dates before this code runs
    if check_out <= check_in:
        raise HTTPException(status_code=400, detail="check_out must be after check_in")

    try:
        return fetch_prices(check_in.isoformat(), check_out.isoformat(), adults, children)
    except ValueError as error:
        # Travelodge failed, blocked us, or had no prices: say so instead of returning nothing
        raise HTTPException(status_code=502, detail=str(error))
