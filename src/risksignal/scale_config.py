from __future__ import annotations

import hashlib
import math
import random
from datetime import UTC, date, datetime, timedelta


PROJECT = 'risksignal-multicloud'
BULK_ENDPOINT = '/v1/shipments/bulk'
REQUIRED_FIELDS = ('record_id', 'shipment_id', 'distance_km', 'carrier_delay_rate', 'weather_risk', 'delayed')
CATEGORY_FIELD = 'delayed'
NUMERIC_FIELDS = ('distance_km', 'carrier_delay_rate', 'weather_risk')


def stable_id(project: str, seed: int, index: int) -> str:
    return hashlib.sha256(f"{project}:{seed}:{index}".encode()).hexdigest()[:24]


def stable_rng(seed: int, index: int) -> random.Random:
    digest = hashlib.sha256(f"{seed}:{index}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))

def generate_record(index: int, seed: int) -> dict[str, object]:
    rng = stable_rng(seed, index)
    distance = 20 + rng.random() * 4980
    carrier = rng.random() * 0.65
    weather = rng.random()
    logit = -3.2 + distance / 2200 + carrier * 3.1 + weather * 2.0
    probability = 1 / (1 + math.exp(-logit))
    delayed = 1 if rng.random() < probability else 0
    return {"record_id": stable_id(PROJECT, seed, index), "shipment_id": f"shipment-{index:012d}", "distance_km": round(distance, 3), "carrier_delay_rate": round(carrier, 5), "weather_risk": round(weather, 5), "delayed": delayed}

