from pathlib import Path

from risksignal.mlops_scale import train_partitioned
from risksignal.scale_runtime import generate_dataset


def test_partitioned_training_has_holdout_lineage_and_registry(tmp_path: Path) -> None:
    input_dir = tmp_path / "input"
    generate_dataset(input_dir, rows=10000, seed=2026, partition_rows=10_000)
    result = train_partitioned(input_dir, tmp_path / "model")
    assert result["status"] == "LOCAL_TRAINING_VERIFIED"
    assert result.get("holdout_rows", 0) > 0 or result.get("validation_rows", 0) > 0
    assert result["dataset_sha256"]
    assert result["promotion"] in {"PROMOTED", "REJECTED"}
    assert (tmp_path / "model" / "model-registry.json").exists()
    assert (tmp_path / "model" / "training-run.json").exists()
