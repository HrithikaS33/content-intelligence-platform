from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path


FEATURE_COLUMNS = [
    "genre_popularity_index",
    "talent_popularity_index",
    "similar_title_engagement_score",
    "localization_readiness_score",
    "seasonality_index",
    "marketing_to_budget_ratio",
]


@dataclass(frozen=True)
class LaunchFeatures:
    genre_popularity_index: float
    talent_popularity_index: float
    similar_title_engagement_score: float
    localization_readiness_score: float
    seasonality_index: float
    marketing_to_budget_ratio: float


def heuristic_launch_success_probability(features: LaunchFeatures) -> float:
    """No-dependency baseline for launch success scoring."""
    weighted_score = (
        0.20 * features.genre_popularity_index
        + 0.18 * features.talent_popularity_index
        + 0.26 * features.similar_title_engagement_score
        + 0.14 * features.localization_readiness_score
        + 0.12 * features.seasonality_index
        + 0.10 * min(features.marketing_to_budget_ratio / 0.25, 1.0)
    )
    return round(max(0.0, min(weighted_score, 1.0)), 4)


def _sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1 / (1 + z)

    z = math.exp(value)
    return z / (1 + z)


def _feature_value(row: dict[str, float], feature_name: str) -> float:
    if feature_name == "marketing_to_budget_ratio":
        budget = float(row.get("budget_usd", 0.0))
        marketing = float(row.get("marketing_commitment_usd", 0.0))
        return marketing / budget if budget else float(row.get(feature_name, 0.0))

    return float(row.get(feature_name, 0.0))


def model_launch_success_probability(row: dict[str, float], artifact_path: str | Path) -> float:
    with Path(artifact_path).open(encoding="utf-8") as artifact_file:
        artifact = json.load(artifact_file)

    score = float(artifact["intercept"])
    scaler = artifact["scaler"]
    coefficients = artifact["coefficients"]

    for feature_name in artifact["feature_columns"]:
        raw_value = _feature_value(row, feature_name)
        mean = float(scaler["mean"][feature_name])
        std = float(scaler["std"][feature_name])
        scaled_value = (raw_value - mean) / std if std else 0.0
        score += float(coefficients[feature_name]) * scaled_value

    return round(_sigmoid(score), 4)


def success_band(probability: float) -> str:
    if probability >= 0.75:
        return "high_confidence"
    if probability >= 0.60:
        return "promising"
    if probability >= 0.45:
        return "uncertain"
    return "high_risk"


def predict_launch_success(
    row: dict[str, float],
    model_artifact_path: str | Path | None = None,
) -> dict[str, float | str]:
    budget = float(row.get("budget_usd", 0.0))
    marketing = float(row.get("marketing_commitment_usd", 0.0))

    if model_artifact_path and Path(model_artifact_path).exists():
        probability = model_launch_success_probability(row, model_artifact_path)
        model_version = "trained_logistic_regression"
    else:
        features = LaunchFeatures(
            genre_popularity_index=float(row.get("genre_popularity_index", 0.0)),
            talent_popularity_index=float(row.get("talent_popularity_index", 0.0)),
            similar_title_engagement_score=float(row.get("similar_title_engagement_score", 0.0)),
            localization_readiness_score=float(row.get("localization_readiness_score", 0.0)),
            seasonality_index=float(row.get("seasonality_index", 0.0)),
            marketing_to_budget_ratio=marketing / budget if budget else 0.0,
        )
        probability = heuristic_launch_success_probability(features)
        model_version = "heuristic_baseline"

    return {
        "launch_success_probability": probability,
        "success_band": success_band(probability),
        "model_version": model_version,
    }
