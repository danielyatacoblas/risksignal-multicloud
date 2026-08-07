import json
from pathlib import Path

from risksignal.pipeline import run


def test_scores_are_explained_and_economic_threshold_is_recorded(tmp_path: Path) -> None:
    result = run(Path("data/sample"), tmp_path)
    scores = json.loads((tmp_path / "scores.json").read_text(encoding="utf-8"))
    model = json.loads((tmp_path / "model-card.json").read_text(encoding="utf-8"))
    by_id = {item["shipment_id"]: item for item in scores}
    assert 0 <= result["brier_score"] <= 1
    assert result["economic_threshold"] == 0.2
    assert by_id["ship-high-1"]["delay_probability"] > by_id["ship-low-1"]["delay_probability"]
    assert by_id["ship-high-1"]["top_reason"] in model["features"]
    assert model["limitations"]
