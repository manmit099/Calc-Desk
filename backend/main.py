from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
import ast
import math
import operator
import httpx

app = FastAPI(
    title="Calc Desk API",
    description="Python backend for the Calc Desk multifunction calculator.",
    version="1.0.0",
)

# Allows the local frontend to call the API during development.
# In production, frontend and backend are served from the same Render service.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class FinancialRequest(BaseModel):
    calculator: str
    values: list[float] = Field(min_length=2, max_length=4)

def money(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError("The result is not a finite number.")
    return round(value, 2)

@app.get("/api/health")
def health():
    return {"status": "ok", "message": "Calc Desk Python backend is running."}

@app.post("/api/financial/calculate")
def calculate_financial(request: FinancialRequest):
    v = request.values
    if any(not math.isfinite(x) or x < 0 for x in v):
        raise HTTPException(status_code=400, detail="Enter valid non-negative numbers.")

    try:
        if request.calculator == "emi":
            if len(v) != 3:
                raise ValueError("EMI needs loan amount, annual interest rate and years.")
            principal, annual_rate, years = v
            months = years * 12
            if months <= 0:
                raise ValueError("Tenure must be greater than zero.")
            monthly_rate = annual_rate / 1200
            emi = principal / months if monthly_rate == 0 else (
                principal * monthly_rate * (1 + monthly_rate) ** months
                / ((1 + monthly_rate) ** months - 1)
            )
            results = [
                ("Monthly EMI", emi),
                ("Total interest", emi * months - principal),
                ("Total payment", emi * months),
            ]
        elif request.calculator == "sip":
            if len(v) != 3:
                raise ValueError("SIP needs monthly investment, annual return and years.")
            monthly, annual_rate, years = v
            months = int(years * 12)
            if months <= 0:
                raise ValueError("Period must be greater than zero.")
            r = annual_rate / 1200
            future = monthly * months if r == 0 else monthly * (((1 + r) ** months - 1) / r) * (1 + r)
            invested = monthly * months
            results = [
                ("Amount invested", invested),
                ("Estimated returns", future - invested),
                ("Future value", future),
            ]
        elif request.calculator == "lump":
            if len(v) != 4:
                raise ValueError("Compound interest needs principal, rate, years and compounding frequency.")
            principal, annual_rate, years, frequency = v
            if frequency <= 0:
                raise ValueError("Compounding frequency must be greater than zero.")
            final = principal * (1 + annual_rate / 100 / frequency) ** (frequency * years)
            results = [("Interest earned", final - principal), ("Final amount", final)]
        elif request.calculator == "gst":
            if len(v) != 3:
                raise ValueError("GST needs amount, tax rate and mode.")
            amount, tax_rate, mode = v
            if mode not in (1, 2):
                raise ValueError("GST mode must be 1 (add) or 2 (remove).")
            before_tax = amount if mode == 1 else amount / (1 + tax_rate / 100)
            tax = before_tax * tax_rate / 100
            results = [("Price before tax", before_tax), ("Tax", tax), ("Total", before_tax + tax)]
        else:
            raise ValueError("Unknown financial calculator.")
        return {"calculator": request.calculator, "results": [{"label": label, "value": money(value)} for label, value in results]}
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/api/currency/convert")
async def convert_currency(amount: float, from_currency: str, to_currency: str):
    if not math.isfinite(amount):
        raise HTTPException(status_code=400, detail="Amount must be a valid number.")
    base = from_currency.upper().strip()
    target = to_currency.upper().strip()
    if len(base) != 3 or len(target) != 3 or not base.isalpha() or not target.isalpha():
        raise HTTPException(status_code=400, detail="Use valid three-letter currency codes.")
    try:
        url = f"https://open.er-api.com/v6/latest/{base}"
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
        if data.get("result") != "success" or target not in data.get("rates", {}):
            raise HTTPException(status_code=400, detail="Currency not supported by the exchange-rate provider.")
        rate = float(data["rates"][target])
        return {
            "from": base,
            "to": target,
            "amount": amount,
            "exchange_rate": rate,
            "converted_amount": round(amount * rate, 4),
            "provider": "ExchangeRate-API (open.er-api.com)",
            "last_updated": data.get("time_last_update_utc"),
        }
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Exchange-rate service is temporarily unavailable.")

# Serve the frontend from the same Python service for simple deployment.
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
