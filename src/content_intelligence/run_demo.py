from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.launch_success_model import predict_launch_success
from content_intelligence.metric_registry import MetricRegistry
from content_intelligence.metrics import ContentMetricInput, score_content


def main() -> None:
    registry = MetricRegistry.from_json(PROJECT_ROOT / "data_contracts" / "metric_registry.json")
    model_artifact_path = PROJECT_ROOT / "models" / "launch_success_model.json"
    finance_metrics = registry.by_domain("finance")

    title_score = score_content(
        ContentMetricInput(
            title_id="T1001",
            hours_viewed=3_250_000,
            unique_members=1_450_000,
            completion_rate=0.74,
            rewatch_rate=0.18,
            content_cost_usd=72_000_000,
            marketing_spend_usd=12_500_000,
            attributed_subscription_revenue_usd=137_000_000,
            max_hours_viewed=4_000_000,
            max_unique_members=1_800_000,
        )
    )

    launch_prediction = predict_launch_success(
        {
            "budget_usd": 82_000_000,
            "marketing_commitment_usd": 18_000_000,
            "genre_popularity_index": 0.82,
            "talent_popularity_index": 0.74,
            "similar_title_engagement_score": 0.79,
            "localization_readiness_score": 0.93,
            "seasonality_index": 0.88,
        },
        model_artifact_path=model_artifact_path,
    )

    print("Certified finance metrics:")
    for metric in finance_metrics:
        print(f"- {metric.metric_id}: {metric.formula}")

    print("\nExample title score:")
    print(title_score)

    print("\nExample launch prediction:")
    print(launch_prediction)


if __name__ == "__main__":
    main()
