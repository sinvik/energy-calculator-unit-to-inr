import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from pymongo import MongoClient
from pymongo.errors import PyMongoError

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "state_prices.json"

MONGODB_HOST = os.getenv("MONGODB_HOST", "mongodb")
MONGODB_PORT = int(os.getenv("MONGODB_PORT", 27017))
MONGODB_DB = os.getenv("MONGODB_DB", "energycalc")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "calculations")
MONGODB_USER = os.getenv("MONGO_INITDB_ROOT_USERNAME")
MONGODB_PASSWORD = os.getenv("MONGO_INITDB_ROOT_PASSWORD")


def load_state_prices() -> List[Dict[str, object]]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Pricing file not found: {DATA_FILE}")

    with DATA_FILE.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def get_price_by_state(state: str) -> Optional[float]:
    state_lower = state.strip().lower()
    for entry in load_state_prices():
        if entry["state"].strip().lower() == state_lower:
            return float(entry["price_per_unit"])
    return None


def calculate_amount(state: str, units: int) -> Dict[str, object]:
    price = get_price_by_state(state)
    if price is None:
        raise ValueError(f"State not found: {state}")

    amount = round(units * price, 2)
    return {
        "state": state,
        "units": units,
        "price_per_unit": price,
        "amount_payable": amount,
    }


def _get_mongo_client() -> Optional[MongoClient]:
    if MONGODB_USER and MONGODB_PASSWORD:
        uri = f"mongodb://{MONGODB_USER}:{MONGODB_PASSWORD}@{MONGODB_HOST}:{MONGODB_PORT}/"
    else:
        uri = f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/"

    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=3000)
        client.server_info()
        return client
    except PyMongoError:
        return None


def save_calculation(result: Dict[str, object]) -> Optional[str]:
    client = _get_mongo_client()
    if client is None:
        return None

    db = client[MONGODB_DB]
    collection = db[MONGODB_COLLECTION]
    record = {
        "state": result["state"],
        "units": result["units"],
        "price_per_unit": result["price_per_unit"],
        "amount_payable": result["amount_payable"],
    }
    try:
        inserted = collection.insert_one(record)
        return str(inserted.inserted_id)
    except PyMongoError:
        return None


def verify_mongo_connection() -> bool:
    client = _get_mongo_client()
    if client is None:
        return False

    client.close()
    return True
