import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, conint
from client import calculate_amount, get_price_by_state, load_state_prices, save_calculation, verify_mongo_connection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend")
logger.setLevel(logging.INFO)

app = FastAPI(
    title="Energy Consumption Calculator",
    description="Calculate electricity bill by Indian state using state-wise per-unit pricing.",
    version="0.1.0",
)

state_prices = load_state_prices()


@app.on_event("startup")
async def startup_connect_db():
    connected = verify_mongo_connection()
    message = "MongoDB connection successful." if connected else "MongoDB connection failed. Backend will still start, but database persistence may not work."
    logger.info(message)
    print(message)


@app.get("/health")
async def health():
    connected = verify_mongo_connection()
    return {"status": "ok", "mongodb_connected": connected}

class CalculationRequest(BaseModel):
    state: str = Field(..., example="Karnataka")
    units: conint(ge=0) = Field(..., example=120)

class CalculationResponse(BaseModel):
    state: str
    units: int
    price_per_unit: float
    amount_payable: float
    currency: str = "INR"
    message: str

@app.get("/states")
async def list_states():
    return {"states": state_prices}

@app.get("/states/{state_name}")
async def get_state_price(state_name: str):
    price = get_price_by_state(state_name)
    if price is None:
        raise HTTPException(status_code=404, detail=f"State '{state_name}' not found")
    return {"state": state_name, "price_per_unit": price}

@app.post("/calculate", response_model=CalculationResponse)
async def calculate(request: CalculationRequest):
    price = get_price_by_state(request.state)
    if price is None:
        raise HTTPException(status_code=404, detail=f"State '{request.state}' not found")

    result = calculate_amount(request.state, request.units)
    saved_id = save_calculation(result)
    message = "Calculation completed."
    if saved_id is not None:
        message = "Calculation completed and saved to MongoDB."

    return CalculationResponse(
        state=result["state"],
        units=result["units"],
        price_per_unit=result["price_per_unit"],
        amount_payable=result["amount_payable"],
        message=message,
    )
