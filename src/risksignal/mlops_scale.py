from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path

from .scale_runtime import iter_records


FEATURES = ("distance_km", "carrier_delay_rate", "weather_risk")
SCALES = (5000.0, 1.0, 1.0)


def _sigmoid(value: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, value))))


def _holdout(record_id: str) -> bool:
    return int(hashlib.sha256(record_id.encode()).hexdigest()[:8], 16) % 10 == 0


def train_partitioned(input_dir: Path, output_dir: Path, epochs: int = 4) -> dict[str, object]:
    started = time.perf_counter()
    bias = 0.0
    weights = [0.0] * len(FEATURES)
    rate = 0.22
    training_rows = 0
    for epoch in range(epochs):
        epoch_rows = 0
        for record in iter_records(input_dir):
            if _holdout(str(record["record_id"])):
                continue
            vector = [float(record[name]) / scale for name, scale in zip(FEATURES, SCALES)]
            label = float(record["delayed"])
            probability = _sigmoid(bias + sum(weight * value for weight, value in zip(weights, vector)))
            error = probability - label
            step = rate / math.sqrt(epoch + 1)
            bias -= step * error
            weights = [weight - step * error * value for weight, value in zip(weights, vector)]
            epoch_rows += 1
        training_rows = epoch_rows
    brier = 0.0
    baseline_brier = 0.0
    correct = 0
    holdout_rows = 0
    positives = 0
    for record in iter_records(input_dir):
        if not _holdout(str(record["record_id"])):
            continue
        vector = [float(record[name]) / scale for name, scale in zip(FEATURES, SCALES)]
        label = int(record["delayed"])
        probability = _sigmoid(bias + sum(weight * value for weight, value in zip(weights, vector)))
        brier += (probability - label) ** 2
        positives += label
        holdout_rows += 1
        correct += int((probability >= 0.5) == bool(label))
    if holdout_rows == 0:
        raise ValueError("deterministic holdout is empty")
    base_rate = positives / holdout_rows
    for record in iter_records(input_dir):
        if _holdout(str(record["record_id"])):
            baseline_brier += (base_rate - int(record["delayed"])) ** 2
    brier /= holdout_rows
    baseline_brier /= holdout_rows
    manifest = json.loads((input_dir / "manifest.json").read_text(encoding="utf-8"))
    model = {
        "model_version": f"logistic-sgd-{manifest['dataset_sha256'][:12]}",
        "algorithm": "online_logistic_regression_sgd",
        "dataset_sha256": manifest["dataset_sha256"],
        "features": list(FEATURES),
        "bias": round(bias, 8),
        "weights": {name: round(weight, 8) for name, weight in zip(FEATURES, weights)},
        "epochs": epochs,
        "training_rows_per_epoch": training_rows,
        "holdout_rows": holdout_rows,
        "split": "stable hash 10% holdout",
        "metrics": {"brier": round(brier, 6), "baseline_brier": round(baseline_brier, 6), "accuracy_at_0_5": round(correct / holdout_rows, 6)},
        "economic_threshold": 0.2,
        "promotion": "PROMOTED" if brier <= baseline_brier else "REJECTED",
        "rollback_target": "base-rate-v1",
        "memory_strategy": "online SGD; constant model memory",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "model-registry.json").write_text(json.dumps(model, indent=2), encoding="utf-8")
    evidence = {"project": "risksignal-multicloud", "status": "LOCAL_TRAINING_VERIFIED", "rows": manifest["rows"], "elapsed_seconds": round(time.perf_counter() - started, 6), **model}
    (output_dir / "training-run.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    return evidence
