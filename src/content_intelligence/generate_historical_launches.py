from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path


CONTENT_TYPES = ["series", "film", "docuseries", "special"]
GENRES = ["thriller", "drama", "comedy", "food", "family", "sci_fi", "romance", "action"]
REGIONS = [
    ("US", "tier_1"),
    ("GB", "tier_1"),
    ("BR", "tier_2"),
    ("JP", "tier_2"),
    ("IN", "tier_2"),
    ("MX", "tier_3"),
]


def _sigmoid(value: float) -> float:
    return 1 / (1 + math.exp(-value))


def build_historical_launch_rows(seed: int = 11, row_count: int = 180) -> list[dict[str, object]]:
    random.seed(seed)
    rows: list[dict[str, object]] = []

    for index in range(row_count):
        content_type = random.choice(CONTENT_TYPES)
        genre = random.choice(GENRES)
        region_id, market_tier = random.choice(REGIONS)
        launch_month = random.randint(1, 12)

        base_budget = {
            "series": 68_000_000,
            "film": 42_000_000,
            "docuseries": 15_000_000,
            "special": 7_000_000,
        }[content_type]
        budget_usd = base_budget * random.uniform(0.55, 1.65)
        marketing_to_budget_ratio = random.uniform(0.04, 0.34)
        marketing_commitment_usd = budget_usd * marketing_to_budget_ratio

        genre_popularity_index = random.betavariate(3, 2)
        talent_popularity_index = random.betavariate(2.5, 2.4)
        similar_title_engagement_score = random.betavariate(3.2, 2.0)
        localization_readiness_score = random.betavariate(5.0, 1.8)
        seasonality_index = random.betavariate(2.4, 2.3)

        tier_effect = {"tier_1": 0.08, "tier_2": 0.03, "tier_3": -0.04}[market_tier]
        genre_effect = 0.06 if genre in {"thriller", "sci_fi", "action"} else 0.0
        holiday_effect = 0.05 if launch_month in {10, 11, 12} else 0.0
        logit = (
            -5.20
            + 1.70 * genre_popularity_index
            + 1.25 * talent_popularity_index
            + 2.35 * similar_title_engagement_score
            + 1.05 * localization_readiness_score
            + 1.00 * seasonality_index
            + 1.35 * min(marketing_to_budget_ratio / 0.25, 1.0)
            + tier_effect
            + genre_effect
            + holiday_effect
            + random.normalvariate(0, 0.16)
        )
        success_probability = _sigmoid(logit)
        successful_launch = 1 if random.random() < success_probability else 0

        actual_28d_hours_viewed = (
            budget_usd
            / 100
            * (0.85 + success_probability)
            * random.uniform(0.75, 1.25)
        )
        actual_completion_rate = max(
            0.20,
            min(
                0.95,
                0.35
                + 0.40 * similar_title_engagement_score
                + 0.15 * genre_popularity_index
                + random.normalvariate(0, 0.07),
            ),
        )

        rows.append(
            {
                "title_id": f"HT{index + 1:04d}",
                "title_name": f"Historical Launch {index + 1:04d}",
                "content_type": content_type,
                "primary_genre": genre,
                "region_id": region_id,
                "market_tier": market_tier,
                "launch_month": launch_month,
                "budget_usd": round(budget_usd, 2),
                "marketing_commitment_usd": round(marketing_commitment_usd, 2),
                "genre_popularity_index": round(genre_popularity_index, 4),
                "talent_popularity_index": round(talent_popularity_index, 4),
                "similar_title_engagement_score": round(similar_title_engagement_score, 4),
                "localization_readiness_score": round(localization_readiness_score, 4),
                "seasonality_index": round(seasonality_index, 4),
                "actual_28d_hours_viewed": round(actual_28d_hours_viewed, 2),
                "actual_completion_rate": round(actual_completion_rate, 4),
                "successful_launch": successful_launch,
            }
        )

    return rows


def write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/generated/historical_launches.csv")
    parser.add_argument("--rows", type=int, default=180)
    parser.add_argument("--seed", type=int, default=11)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = Path(args.output)
    write_rows(output_path, build_historical_launch_rows(seed=args.seed, row_count=args.rows))
    print(f"Wrote historical launch training data to {output_path}")


if __name__ == "__main__":
    main()
