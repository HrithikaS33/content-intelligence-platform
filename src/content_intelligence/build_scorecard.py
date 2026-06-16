from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from content_intelligence.metrics import ContentMetricInput, score_content

DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "generated"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "reports" / "content_scorecard.md"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def _bool(value: str) -> bool:
    return value.lower() in {"true", "1", "yes"}


def build_title_scorecard(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict[str, object]]:
    titles = {row["title_id"]: row for row in _read_csv(data_dir / "dim_title.csv")}
    sessions = _read_csv(data_dir / "fact_viewing_session.csv")
    costs = _read_csv(data_dir / "fact_title_cost.csv")
    marketing = _read_csv(data_dir / "fact_marketing_spend.csv")

    engagement: dict[str, dict[str, object]] = defaultdict(
        lambda: {
            "starts": 0,
            "minutes_viewed": 0.0,
            "members": set(),
            "completion_sum": 0.0,
            "rewatches": 0,
        }
    )
    for session in sessions:
        title_id = session["title_id"]
        engagement[title_id]["starts"] += 1
        engagement[title_id]["minutes_viewed"] += float(session["minutes_viewed"])
        engagement[title_id]["members"].add(session["member_id"])
        engagement[title_id]["completion_sum"] += float(session["percent_completed"])
        engagement[title_id]["rewatches"] += 1 if _bool(session["is_rewatch"]) else 0

    content_costs: dict[str, float] = defaultdict(float)
    for row in costs:
        content_costs[row["title_id"]] += float(row["cost_amount_usd"])

    marketing_spend: dict[str, float] = defaultdict(float)
    for row in marketing:
        marketing_spend[row["title_id"]] += float(row["spend_usd"])

    max_hours = max((values["minutes_viewed"] / 60.0 for values in engagement.values()), default=1.0)
    max_members = max((len(values["members"]) for values in engagement.values()), default=1)

    scorecard: list[dict[str, object]] = []
    for title_id, title in titles.items():
        values = engagement[title_id]
        starts = int(values["starts"])
        hours_viewed = float(values["minutes_viewed"]) / 60.0
        unique_members = len(values["members"])
        completion_rate = float(values["completion_sum"]) / starts if starts else 0.0
        rewatch_rate = int(values["rewatches"]) / starts if starts else 0.0

        # Demo data does not include subscriber attribution. This approximates lifecycle revenue
        # from observed demand so the scorecard can demonstrate the ROI framework end to end.
        estimated_attributed_revenue = starts * 1_400_000 + unique_members * 125_000
        score = score_content(
            ContentMetricInput(
                title_id=title_id,
                hours_viewed=hours_viewed,
                unique_members=unique_members,
                completion_rate=completion_rate,
                rewatch_rate=rewatch_rate,
                content_cost_usd=content_costs[title_id],
                marketing_spend_usd=marketing_spend[title_id],
                attributed_subscription_revenue_usd=estimated_attributed_revenue,
                max_hours_viewed=max_hours,
                max_unique_members=max_members,
            )
        )

        scorecard.append(
            {
                "title_id": title_id,
                "title_name": title["title_name"],
                "genre": title["primary_genre"],
                "starts": starts,
                "hours_viewed": round(hours_viewed, 2),
                "completion_rate": round(completion_rate, 4),
                "engagement_score": score.engagement_score,
                "content_roi": score.content_roi,
                "cost_per_engaged_hour": score.cost_per_engaged_hour,
                "performance_tier": score.performance_tier,
            }
        )

    return sorted(scorecard, key=lambda row: float(row["engagement_score"]), reverse=True)


def render_markdown(scorecard: list[dict[str, object]]) -> str:
    lines = [
        "# Content Performance Scorecard",
        "",
        "This report is generated from the sample content, viewing, cost, and marketing data.",
        "",
        "| Rank | Title | Genre | Starts | Hours Viewed | Completion | Engagement | ROI | Cost / Engaged Hour | Tier |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for rank, row in enumerate(scorecard, start=1):
        lines.append(
            "| {rank} | {title_name} | {genre} | {starts} | {hours_viewed} | {completion_rate:.2%} | "
            "{engagement_score} | {content_roi:.2f} | ${cost_per_engaged_hour:,.2f} | {performance_tier} |".format(
                rank=rank,
                title_name=row["title_name"],
                genre=row["genre"],
                starts=row["starts"],
                hours_viewed=row["hours_viewed"],
                completion_rate=row["completion_rate"],
                engagement_score=row["engagement_score"],
                content_roi=row["content_roi"],
                cost_per_engaged_hour=row["cost_per_engaged_hour"],
                performance_tier=row["performance_tier"],
            )
        )

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Engagement is normalized across the sample title set.",
            "- ROI uses estimated attributed revenue because this local demo does not include real subscriber attribution.",
            "- In production, ROI would be backed by experimentation, causal attribution, or finance-approved contribution logic.",
        ]
    )
    return "\n".join(lines)


def write_scorecard(data_dir: Path = DEFAULT_DATA_DIR, output_path: Path = DEFAULT_OUTPUT_PATH) -> Path:
    scorecard = build_title_scorecard(data_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_markdown(scorecard), encoding="utf-8")
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_PATH))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = write_scorecard(data_dir=Path(args.data_dir), output_path=Path(args.output))
    print(f"Wrote content scorecard to {output_path}")


if __name__ == "__main__":
    main()
