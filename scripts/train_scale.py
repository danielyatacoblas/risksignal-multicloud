from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from risksignal.mlops_scale import train_partitioned


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate from partitioned NDJSON with bounded memory")
    parser.add_argument("--input", type=Path, default=Path("artifacts/scale-input"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/mlops-scale"))
    args = parser.parse_args()
    print(json.dumps(train_partitioned(args.input, args.output), indent=2))


if __name__ == "__main__":
    main()
