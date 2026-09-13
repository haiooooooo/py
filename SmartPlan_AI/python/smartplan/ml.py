from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


FEATURES = [
    "attendance_rate",
    "self_study_hours",
    "prior_gpa",
    "failed_courses",
    "missed_assignments",
    "sleep_hours",
    "credits",
    "commute_minutes",
]
TARGET = "pass_label"


@dataclass(frozen=True, slots=True)
class TrainingOutput:
    metrics: dict[str, dict[str, float]]
    confusion_matrix: list[list[int]]
    deployed_model: str
    test_size: int


def generate_student_history(rows: int = 2400, seed: int = 121033) -> pd.DataFrame:
    """Create a deterministic, documented synthetic dataset for teaching."""
    if rows < 100:
        raise ValueError("rows must be at least 100")
    rng = np.random.default_rng(seed)

    attendance = np.clip(rng.beta(7.5, 1.8, rows), 0.48, 1.0)
    study = np.clip(rng.gamma(3.2, 3.0, rows), 0.5, 28.0)
    gpa = np.clip(rng.normal(2.8, 0.62, rows), 1.0, 4.0)
    failed = np.clip(rng.poisson(0.65, rows), 0, 4)
    missed = np.clip(rng.poisson(1.15, rows), 0, 6)
    sleep = np.clip(rng.normal(6.75, 1.0, rows), 4.0, 9.0)
    credits = rng.integers(9, 25, rows)
    commute = np.clip(rng.gamma(2.3, 18.0, rows), 0, 120)

    # Ground-truth mechanism is deliberately mostly linear so the deployed
    # logistic model is both competitive and explainable.
    logit = (
        -3.15
        + 4.10 * attendance
        + 0.075 * study
        + 0.86 * (gpa - 2.5)
        - 0.52 * failed
        - 0.43 * missed
        + 0.24 * (sleep - 6.5)
        - 0.075 * np.maximum(credits - 18, 0)
        - 0.0065 * commute
        + rng.normal(0, 0.48, rows)
    )
    # A moderate temperature creates learnable separation while retaining
    # overlap between classes, so the evaluation is neither trivial nor random.
    probability = 1.0 / (1.0 + np.exp(-2.35 * logit))
    passed = rng.binomial(1, probability)

    return pd.DataFrame(
        {
            "student_id": [f"SYN-{index + 1:05d}" for index in range(rows)],
            "attendance_rate": np.round(attendance, 3),
            "self_study_hours": np.round(study, 2),
            "prior_gpa": np.round(gpa, 2),
            "failed_courses": failed.astype(int),
            "missed_assignments": missed.astype(int),
            "sleep_hours": np.round(sleep, 2),
            "credits": credits.astype(int),
            "commute_minutes": np.round(commute, 1),
            "pass_label": passed.astype(int),
        }
    )


def _metric_record(y_true: pd.Series, prediction: np.ndarray, probability: np.ndarray) -> dict[str, float]:
    return {
        "accuracy": round(float(accuracy_score(y_true, prediction)), 4),
        "precision": round(float(precision_score(y_true, prediction, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, prediction, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, prediction, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probability)), 4),
    }


def train_and_export(
    dataframe: pd.DataFrame,
    artifact_dir: str | Path,
    *,
    random_state: int = 121033,
) -> TrainingOutput:
    artifact_path = Path(artifact_dir)
    artifact_path.mkdir(parents=True, exist_ok=True)
    missing = set((*FEATURES, TARGET)).difference(dataframe.columns)
    if missing:
        raise ValueError(f"Dataset is missing columns: {sorted(missing)}")

    x_train, x_test, y_train, y_test = train_test_split(
        dataframe[FEATURES],
        dataframe[TARGET],
        test_size=0.25,
        stratify=dataframe[TARGET],
        random_state=random_state,
    )

    models = {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "classifier",
                    LogisticRegression(max_iter=2000, class_weight="balanced", random_state=random_state),
                ),
            ]
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=5, min_samples_leaf=25, class_weight="balanced", random_state=random_state
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=220,
            max_depth=8,
            min_samples_leaf=10,
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1,
        ),
    }

    metrics: dict[str, dict[str, float]] = {}
    fitted: dict[str, object] = {}
    for name, model in models.items():
        model.fit(x_train, y_train)
        prediction = model.predict(x_test)
        probability = model.predict_proba(x_test)[:, 1]
        metrics[name] = _metric_record(y_test, prediction, probability)
        fitted[name] = model

    # Deployment is intentionally the transparent model; model comparison is
    # retained so the choice can be defended rather than assumed.
    deployed_name = "Logistic Regression"
    deployed = fitted[deployed_name]
    deployed_prediction = deployed.predict(x_test)
    matrix = confusion_matrix(y_test, deployed_prediction, labels=[0, 1]).astype(int).tolist()

    joblib.dump(deployed, artifact_path / "pass_model.joblib")
    scaler = deployed.named_steps["scaler"]
    classifier = deployed.named_steps["classifier"]
    browser_model = {
        "features": FEATURES,
        "mean": scaler.mean_.round(8).tolist(),
        "scale": scaler.scale_.round(8).tolist(),
        "coefficient": classifier.coef_[0].round(8).tolist(),
        "intercept": round(float(classifier.intercept_[0]), 8),
        "positive_class": "pass",
    }
    (artifact_path / "browser_model.json").write_text(
        json.dumps(browser_model, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    output = TrainingOutput(
        metrics=metrics,
        confusion_matrix=matrix,
        deployed_model=deployed_name,
        test_size=len(x_test),
    )
    evaluation = {
        "dataset_rows": len(dataframe),
        "test_rows": output.test_size,
        "positive_rate": round(float(dataframe[TARGET].mean()), 4),
        "deployed_model": output.deployed_model,
        "metrics": output.metrics,
        "confusion_matrix": output.confusion_matrix,
        "seed": random_state,
        "data_type": "synthetic",
    }
    (artifact_path / "evaluation.json").write_text(
        json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return output
