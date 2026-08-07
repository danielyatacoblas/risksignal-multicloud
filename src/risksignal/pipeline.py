from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path


FEATURES = ("distance_km", "carrier_delay_rate", "weather_risk")
SCALES = (1000.0, 1.0, 1.0)


def _sigmoid(value: float) -> float:
    value = max(-30.0, min(30.0, value))
    return 1.0 / (1.0 + math.exp(-value))


def _vector(row: dict[str, str]) -> list[float]:
    return [float(row[name]) / scale for name, scale in zip(FEATURES, SCALES)]


def _train(rows: list[dict[str, str]]) -> tuple[float, list[float]]:
    bias = 0.0
    weights = [0.0] * len(FEATURES)
    rate = 0.35
    for _ in range(1800):
        bias_gradient = 0.0
        gradients = [0.0] * len(weights)
        for row in rows:
            vector = _vector(row)
            label = float(row["delayed"])
            probability = _sigmoid(bias + sum(weight * value for weight, value in zip(weights, vector)))
            error = probability - label
            bias_gradient += error
            for index, value in enumerate(vector):
                gradients[index] += error * value
        bias -= rate * bias_gradient / len(rows)
        weights = [weight - rate * gradient / len(rows) for weight, gradient in zip(weights, gradients)]
    return bias, weights


def run(input_dir: Path, output_dir: Path) -> dict[str, object]:
    with (input_dir / "shipments.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if any(row["delayed"] not in {"0", "1"} for row in rows):
        raise ValueError("delayed must be binary")
    bias, weights = _train(rows)
    false_positive_cost = 80.0
    false_negative_cost = 320.0
    threshold = false_positive_cost / (false_positive_cost + false_negative_cost)
    predictions = []
    brier = 0.0
    for row in rows:
        vector = _vector(row)
        contributions = {name: round(weight * value, 4) for name, weight, value in zip(FEATURES, weights, vector)}
        probability = _sigmoid(bias + sum(contributions.values()))
        label = int(row["delayed"])
        brier += (probability - label) ** 2
        top_reason = max(contributions, key=lambda name: abs(contributions[name]))
        predictions.append(
            {
                "shipment_id": row["shipment_id"],
                "delay_probability": round(probability, 4),
                "alert": probability >= threshold,
                "top_reason": top_reason,
                "contributions": contributions,
                "actual": label,
            }
        )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "scores.json").write_text(json.dumps(predictions, indent=2), encoding="utf-8")
    dataset_hash = hashlib.sha256((input_dir / "shipments.csv").read_bytes()).hexdigest()[:12]
    model = {
        "model_version": f"logistic-{dataset_hash}",
        "features": list(FEATURES),
        "bias": round(bias, 6),
        "weights": {name: round(weight, 6) for name, weight in zip(FEATURES, weights)},
        "economic_threshold": threshold,
        "costs": {"false_positive": false_positive_cost, "false_negative": false_negative_cost},
        "brier_score_training_demo": round(brier / len(rows), 4),
        "limitations": "Synthetic in-sample demo; production requires temporal holdout and calibration monitoring.",
    }
    (output_dir / "model-card.json").write_text(json.dumps(model, indent=2), encoding="utf-8")
    return {
        "project": "risksignal-multicloud",
        "status": "LOCAL_VERIFIED",
        "shipments": len(rows),
        "alerts": sum(item["alert"] for item in predictions),
        "economic_threshold": threshold,
        "brier_score": model["brier_score_training_demo"],
    }
