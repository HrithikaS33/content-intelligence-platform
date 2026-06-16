from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.build_scorecard import build_title_scorecard, write_scorecard


class ScorecardTest(unittest.TestCase):
    def test_scorecard_builds_rows_for_generated_titles(self) -> None:
        scorecard = build_title_scorecard(PROJECT_ROOT / "data" / "generated")

        self.assertEqual(len(scorecard), 5)
        self.assertIn("engagement_score", scorecard[0])
        self.assertGreaterEqual(scorecard[0]["engagement_score"], scorecard[-1]["engagement_score"])

    def test_scorecard_writes_markdown_report(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "scorecard.md"
            result_path = write_scorecard(
                data_dir=PROJECT_ROOT / "data" / "generated",
                output_path=output_path,
            )

            contents = result_path.read_text(encoding="utf-8")

        self.assertIn("# Content Performance Scorecard", contents)
        self.assertIn("| Rank | Title |", contents)


if __name__ == "__main__":
    unittest.main()
