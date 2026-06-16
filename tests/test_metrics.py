from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.launch_success_model import predict_launch_success
from content_intelligence.metric_registry import MetricRegistry
from content_intelligence.metrics import ContentMetricInput, content_roi, engagement_score, score_content


class MetricFrameworkTest(unittest.TestCase):
    def test_engagement_score_uses_weighted_normalized_inputs(self) -> None:
        score = engagement_score(
            hours_viewed=500,
            unique_members=200,
            completion_rate=0.80,
            rewatch_rate=0.20,
            max_hours_viewed=1000,
            max_unique_members=400,
        )

        self.assertEqual(score, 53.0)

    def test_content_roi_compares_revenue_to_total_investment(self) -> None:
        roi = content_roi(
            content_cost_usd=100,
            marketing_spend_usd=25,
            attributed_subscription_revenue_usd=200,
        )

        self.assertEqual(roi, 0.6)

    def test_score_content_assigns_breakout_tier(self) -> None:
        result = score_content(
            ContentMetricInput(
                title_id="T1",
                hours_viewed=950,
                unique_members=900,
                completion_rate=0.88,
                rewatch_rate=0.35,
                content_cost_usd=100,
                marketing_spend_usd=50,
                attributed_subscription_revenue_usd=300,
                max_hours_viewed=1000,
                max_unique_members=1000,
            )
        )

        self.assertEqual(result.performance_tier, "breakout")
        self.assertEqual(result.revenue_to_cost_ratio, 2.0)

    def test_registry_filters_metrics_by_domain(self) -> None:
        registry = MetricRegistry.from_json(PROJECT_ROOT / "data_contracts" / "metric_registry.json")

        finance_metric_ids = {metric.metric_id for metric in registry.by_domain("finance")}

        self.assertEqual(finance_metric_ids, {"cost_per_engaged_hour", "content_roi"})

    def test_launch_prediction_returns_probability_and_band(self) -> None:
        prediction = predict_launch_success(
            {
                "budget_usd": 100,
                "marketing_commitment_usd": 25,
                "genre_popularity_index": 0.90,
                "talent_popularity_index": 0.80,
                "similar_title_engagement_score": 0.85,
                "localization_readiness_score": 0.95,
                "seasonality_index": 0.90,
            }
        )

        self.assertGreaterEqual(prediction["launch_success_probability"], 0.75)
        self.assertEqual(prediction["success_band"], "high_confidence")
        self.assertEqual(prediction["model_version"], "heuristic_baseline")

    def test_launch_prediction_can_use_model_artifact(self) -> None:
        artifact = {
            "feature_columns": [
                "genre_popularity_index",
                "talent_popularity_index",
                "similar_title_engagement_score",
                "localization_readiness_score",
                "seasonality_index",
                "marketing_to_budget_ratio",
            ],
            "intercept": 1.5,
            "coefficients": {
                "genre_popularity_index": 0.4,
                "talent_popularity_index": 0.4,
                "similar_title_engagement_score": 0.6,
                "localization_readiness_score": 0.3,
                "seasonality_index": 0.2,
                "marketing_to_budget_ratio": 0.5,
            },
            "scaler": {
                "mean": {
                    "genre_popularity_index": 0.5,
                    "talent_popularity_index": 0.5,
                    "similar_title_engagement_score": 0.5,
                    "localization_readiness_score": 0.5,
                    "seasonality_index": 0.5,
                    "marketing_to_budget_ratio": 0.1,
                },
                "std": {
                    "genre_popularity_index": 0.2,
                    "talent_popularity_index": 0.2,
                    "similar_title_engagement_score": 0.2,
                    "localization_readiness_score": 0.2,
                    "seasonality_index": 0.2,
                    "marketing_to_budget_ratio": 0.1,
                },
            },
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            artifact_path = Path(temp_dir) / "model.json"
            artifact_path.write_text(json.dumps(artifact), encoding="utf-8")

            prediction = predict_launch_success(
                {
                    "budget_usd": 100,
                    "marketing_commitment_usd": 25,
                    "genre_popularity_index": 0.9,
                    "talent_popularity_index": 0.8,
                    "similar_title_engagement_score": 0.9,
                    "localization_readiness_score": 0.8,
                    "seasonality_index": 0.7,
                },
                model_artifact_path=artifact_path,
            )

        self.assertGreater(prediction["launch_success_probability"], 0.95)
        self.assertEqual(prediction["model_version"], "trained_logistic_regression")


if __name__ == "__main__":
    unittest.main()
