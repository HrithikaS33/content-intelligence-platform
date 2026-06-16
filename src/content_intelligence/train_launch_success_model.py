from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.generate_historical_launches import build_historical_launch_rows, write_rows
from content_intelligence.launch_success_model import FEATURE_COLUMNS


LABEL_COLUMN = "successful_launch"


def _sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1 / (1 + z)

    z = math.exp(value)
    return z / (1 + z)


def _read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def _feature_value(row: dict[str, str], feature_name: str) -> float:
    if feature_name == "marketing_to_budget_ratio":
        budget = float(row["budget_usd"])
        marketing = float(row["marketing_commitment_usd"])
        return marketing / budget if budget else 0.0

    return float(row[feature_name])


def _build_matrix(rows: list[dict[str, str]]) -> tuple[list[list[float]], list[int]]:
    matrix = [[_feature_value(row, feature_name) for feature_name in FEATURE_COLUMNS] for row in rows]
    labels = [int(row[LABEL_COLUMN]) for row in rows]
    return matrix, labels


def _fit_scaler(matrix: list[list[float]]) -> tuple[list[float], list[float]]:
    means: list[float] = []
    stds: list[float] = []
    column_count = len(matrix[0])

    for column_index in range(column_count):
        values = [row[column_index] for row in matrix]
        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / len(values)
        std = math.sqrt(variance) or 1.0
        means.append(mean)
        stds.append(std)

    return means, stds


def _transform(matrix: list[list[float]], means: list[float], stds: list[float]) -> list[list[float]]:
    return [
        [(value - means[column_index]) / stds[column_index] for column_index, value in enumerate(row)]
        for row in matrix
    ]


def _train_logistic_regression(
    matrix: list[list[float]],
    labels: list[int],
    learning_rate: float,
    epochs: int,
    l2_penalty: float,
) -> tuple[list[float], float]:
    row_count = len(matrix)
    column_count = len(matrix[0])
    weights = [0.0] * column_count
    intercept = 0.0

    for _ in range(epochs):
        weight_gradients = [0.0] * column_count
        intercept_gradient = 0.0

        for features, label in zip(matrix, labels):
            score = intercept + sum(weight * value for weight, value in zip(weights, features))
            error = _sigmoid(score) - label
            intercept_gradient += error

            for column_index, value in enumerate(features):
                weight_gradients[column_index] += error * value

        intercept -= learning_rate * intercept_gradient / row_count
        for column_index in range(column_count):
            gradient = weight_gradients[column_index] / row_count + l2_penalty * weights[column_index]
            weights[column_index] -= learning_rate * gradient

    return weights, intercept


def _predict_probabilities(matrix: list[list[float]], weights: list[float], intercept: float) -> list[float]:
    return [
        _sigmoid(intercept + sum(weight * value for weight, value in zip(weights, features)))
        for features in matrix
    ]


def _roc_auc(labels: list[int], probabilities: list[float]) -> float:
    positives = sum(labels)
    negatives = len(labels) - positives
    if positives == 0 or negatives == 0:
        return 0.0

    ranked = sorted(zip(probabilities, labels), key=lambda item: item[0])
    positive_rank_sum = sum(rank for rank, (_, label) in enumerate(ranked, start=1) if label == 1)
    auc = (positive_rank_sum - positives * (positives + 1) / 2) / (positives * negatives)
    return round(auc, 4)


def _evaluate(labels: list[int], probabilities: list[float], threshold: float) -> dict[str, float | int]:
    predictions = [1 if probability >= threshold else 0 for probability in probabilities]
    true_positive = sum(1 for prediction, label in zip(predictions, labels) if prediction == 1 and label == 1)
    true_negative = sum(1 for prediction, label in zip(predictions, labels) if prediction == 0 and label == 0)
    false_positive = sum(1 for prediction, label in zip(predictions, labels) if prediction == 1 and label == 0)
    false_negative = sum(1 for prediction, label in zip(predictions, labels) if prediction == 0 and label == 1)

    accuracy = (true_positive + true_negative) / len(labels)
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0

    return {
        "rows": len(labels),
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "roc_auc": _roc_auc(labels, probabilities),
        "true_positive": true_positive,
        "true_negative": true_negative,
        "false_positive": false_positive,
        "false_negative": false_negative,
    }


def train_model(
    input_path: Path,
    output_path: Path,
    seed: int,
    epochs: int,
    learning_rate: float,
    threshold: float,
) -> dict[str, object]:
    if not input_path.exists():
        write_rows(input_path, build_historical_launch_rows(seed=seed))

    rows = _read_rows(input_path)
    random.Random(seed).shuffle(rows)
    split_index = int(len(rows) * 0.80)
    train_rows = rows[:split_index]
    test_rows = rows[split_index:]

    train_matrix, train_labels = _build_matrix(train_rows)
    test_matrix, test_labels = _build_matrix(test_rows)
    means, stds = _fit_scaler(train_matrix)
    scaled_train_matrix = _transform(train_matrix, means, stds)
    scaled_test_matrix = _transform(test_matrix, means, stds)

    weights, intercept = _train_logistic_regression(
        scaled_train_matrix,
        train_labels,
        learning_rate=learning_rate,
        epochs=epochs,
        l2_penalty=0.01,
    )
    probabilities = _predict_probabilities(scaled_test_matrix, weights, intercept)
    metrics = _evaluate(test_labels, probabilities, threshold)

    artifact: dict[str, object] = {
        "model_type": "logistic_regression",
        "model_version": "launch_success_logreg_v1",
        "feature_columns": FEATURE_COLUMNS,
        "label_column": LABEL_COLUMN,
        "threshold": threshold,
        "intercept": round(intercept, 8),
        "coefficients": {
            feature_name: round(weights[index], 8)
            for index, feature_name in enumerate(FEATURE_COLUMNS)
        },
        "scaler": {
            "mean": {
                feature_name: round(means[index], 8)
                for index, feature_name in enumerate(FEATURE_COLUMNS)
            },
            "std": {
                feature_name: round(stds[index], 8)
                for index, feature_name in enumerate(FEATURE_COLUMNS)
            },
        },
        "metrics": metrics,
        "training_rows": len(train_rows),
        "test_rows": len(test_rows),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    return artifact


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/generated/historical_launches.csv")
    parser.add_argument("--output", default="models/launch_success_model.json")
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--epochs", type=int, default=2200)
    parser.add_argument("--learning-rate", type=float, default=0.08)
    parser.add_argument("--threshold", type=float, default=0.50)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    artifact = train_model(
        input_path=Path(args.input),
        output_path=Path(args.output),
        seed=args.seed,
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        threshold=args.threshold,
    )

    metrics = artifact["metrics"]
    print(f"Wrote launch success model artifact to {args.output}")
    print(
        "Evaluation: "
        f"accuracy={metrics['accuracy']}, "
        f"precision={metrics['precision']}, "
        f"recall={metrics['recall']}, "
        f"roc_auc={metrics['roc_auc']}"
    )


if __name__ == "__main__":
    main()
