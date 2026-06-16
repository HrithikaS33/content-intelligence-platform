from __future__ import annotations

import csv
from pathlib import Path
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.data_quality import (
    run_quality_checks,
    summarize_results,
    validate_generated_data,
)


class DataQualityTest(unittest.TestCase):
    def test_current_project_data_passes_quality_checks(self) -> None:
        results = run_quality_checks(
            data_dir=PROJECT_ROOT / "data" / "generated",
            registry_path=PROJECT_ROOT / "data_contracts" / "metric_registry.json",
            model_path=PROJECT_ROOT / "models" / "launch_success_model.json",
        )
        summary = summarize_results(results)

        self.assertEqual(summary["failed"], 0)
        self.assertGreater(summary["passed"], 20)

    def test_duplicate_sessions_fail_quality_check(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            self._write_csv(
                data_dir / "dim_title.csv",
                [{"title_id": "T1", "title_name": "Test", "content_type": "film", "primary_genre": "drama"}],
            )
            self._write_csv(
                data_dir / "dim_region.csv",
                [{"region_id": "US", "region_name": "United States", "market_tier": "tier_1"}],
            )
            self._write_csv(
                data_dir / "fact_viewing_session.csv",
                [
                    {
                        "session_id": "S1",
                        "title_id": "T1",
                        "region_id": "US",
                        "member_id": "M1",
                        "minutes_viewed": "30",
                        "percent_completed": "0.80",
                    },
                    {
                        "session_id": "S1",
                        "title_id": "T1",
                        "region_id": "US",
                        "member_id": "M2",
                        "minutes_viewed": "45",
                        "percent_completed": "0.90",
                    },
                ],
            )
            self._write_csv(
                data_dir / "fact_title_cost.csv",
                [{"cost_id": "C1", "title_id": "T1", "cost_amount_usd": "100"}],
            )
            self._write_csv(
                data_dir / "fact_marketing_spend.csv",
                [{"spend_id": "M1", "title_id": "T1", "region_id": "US", "spend_usd": "50"}],
            )
            self._write_csv(
                data_dir / "historical_launches.csv",
                [
                    {
                        "genre_popularity_index": "0.5",
                        "talent_popularity_index": "0.5",
                        "similar_title_engagement_score": "0.5",
                        "localization_readiness_score": "0.5",
                        "seasonality_index": "0.5",
                        "successful_launch": "1",
                        "budget_usd": "100",
                        "marketing_commitment_usd": "20",
                    }
                ],
            )

            results = validate_generated_data(data_dir)

        duplicate_check = next(result for result in results if result.check_name == "fact_viewing_session_session_id_unique")
        self.assertFalse(duplicate_check.passed)

    def _write_csv(self, path: Path, rows: list[dict[str, str]]) -> None:
        with path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    unittest.main()
