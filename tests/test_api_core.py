from __future__ import annotations

from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.api_core import DomainNotFoundError, MetricAbstractionService, MetricNotFoundError


class MetricAbstractionServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.service = MetricAbstractionService(
            registry_path=PROJECT_ROOT / "data_contracts" / "metric_registry.json",
            model_artifact_path=PROJECT_ROOT / "models" / "launch_success_model.json",
        )

    def test_health_reports_domains_and_model_status(self) -> None:
        health = self.service.health()

        self.assertEqual(health["status"], "ok")
        self.assertIn("finance", health["domains"])
        self.assertTrue(health["model_artifact_available"])

    def test_list_metrics_filters_by_domain_and_certification(self) -> None:
        metrics = self.service.list_metrics(stakeholder_domain="finance", certified=True)

        self.assertEqual(
            {metric["metric_id"] for metric in metrics},
            {"content_roi", "cost_per_engaged_hour"},
        )

    def test_get_metric_returns_lineage_url(self) -> None:
        metric = self.service.get_metric("content_roi")

        self.assertEqual(metric["owner"], "content-finance-analytics")
        self.assertEqual(metric["lineage_url"], "/metrics/content_roi/lineage")

    def test_missing_metric_raises_domain_error(self) -> None:
        with self.assertRaises(MetricNotFoundError):
            self.service.get_metric("missing_metric")

    def test_get_domain_returns_metrics(self) -> None:
        domain = self.service.get_domain("content_strategy")

        self.assertEqual(domain["metric_count"], 2)

    def test_missing_domain_raises_domain_error(self) -> None:
        with self.assertRaises(DomainNotFoundError):
            self.service.get_domain("not_a_domain")

    def test_predict_launch_uses_model_artifact(self) -> None:
        prediction = self.service.predict_launch(
            {
                "title_id": "T9001",
                "region_id": "US",
                "planned_launch_date": "2026-10-03",
                "budget_usd": 82_000_000,
                "marketing_commitment_usd": 18_000_000,
                "genre_popularity_index": 0.82,
                "talent_popularity_index": 0.74,
                "similar_title_engagement_score": 0.79,
                "localization_readiness_score": 0.93,
                "seasonality_index": 0.88,
            }
        )

        self.assertEqual(prediction["model_version"], "trained_logistic_regression")
        self.assertEqual(prediction["success_band"], "high_confidence")


if __name__ == "__main__":
    unittest.main()
