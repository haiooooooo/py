from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from smartplan.ml import generate_student_history, train_and_export  # noqa: E402


def main() -> None:
    data_dir = PROJECT_ROOT / "data"
    artifact_dir = PROJECT_ROOT / "artifacts"
    data_dir.mkdir(parents=True, exist_ok=True)
    history = generate_student_history()
    history.to_csv(data_dir / "student_history_synthetic.csv", index=False)
    output = train_and_export(history, artifact_dir)
    print(
        json.dumps(
            {
                "rows": len(history),
                "deployed_model": output.deployed_model,
                "metrics": output.metrics,
                "confusion_matrix": output.confusion_matrix,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
