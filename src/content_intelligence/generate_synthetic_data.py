from __future__ import annotations

import argparse
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path


TITLES = [
    ("T1001", "Shadow Harbor", "series", "thriller", 55, True),
    ("T1002", "The Last Orchard", "film", "drama", 118, True),
    ("T1003", "Laugh Track Live", "special", "comedy", 64, False),
    ("T1004", "Deep Blue Kitchen", "docuseries", "food", 42, True),
    ("T1005", "Orbit Kids", "series", "family", 24, False),
]

REGIONS = [
    ("US", "United States", "tier_1", "en", "USD"),
    ("GB", "United Kingdom", "tier_1", "en", "GBP"),
    ("BR", "Brazil", "tier_2", "pt", "BRL"),
    ("JP", "Japan", "tier_2", "ja", "JPY"),
]


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_titles() -> list[dict[str, object]]:
    return [
        {
            "title_id": title_id,
            "title_name": title_name,
            "content_type": content_type,
            "primary_genre": genre,
            "runtime_minutes": runtime,
            "is_original": is_original,
            "release_date": "2026-01-01",
        }
        for title_id, title_name, content_type, genre, runtime, is_original in TITLES
    ]


def build_regions() -> list[dict[str, object]]:
    return [
        {
            "region_id": region_id,
            "region_name": region_name,
            "market_tier": market_tier,
            "primary_language": language,
            "currency_code": currency,
        }
        for region_id, region_name, market_tier, language, currency in REGIONS
    ]


def build_viewing_sessions(seed: int, days: int, sessions_per_day: int) -> list[dict[str, object]]:
    random.seed(seed)
    start_date = date(2026, 1, 1)
    rows: list[dict[str, object]] = []

    for day_offset in range(days):
        current_date = start_date + timedelta(days=day_offset)
        for session_number in range(sessions_per_day):
            title = random.choice(TITLES)
            region = random.choice(REGIONS)
            completion = random.betavariate(4, 2)
            rows.append(
                {
                    "session_id": f"S{day_offset:03d}{session_number:05d}",
                    "title_id": title[0],
                    "region_id": region[0],
                    "member_id": f"M{random.randint(10000, 99999)}",
                    "started_at": datetime.combine(current_date, datetime.min.time()).isoformat(),
                    "date_id": current_date.isoformat(),
                    "device_type": random.choice(["tv", "mobile", "tablet", "web"]),
                    "minutes_viewed": round(title[4] * completion, 2),
                    "percent_completed": round(completion, 4),
                    "is_completed": completion >= 0.85,
                    "is_rewatch": random.random() < 0.12,
                    "source_system": "playback_events",
                }
            )

    return rows


def build_costs(seed: int) -> list[dict[str, object]]:
    random.seed(seed)
    cost_rows: list[dict[str, object]] = []
    for title_id, _, content_type, _, _, is_original in TITLES:
        base_cost = {
            "series": 55000000,
            "film": 38000000,
            "special": 5000000,
            "docuseries": 12000000,
        }[content_type]
        original_multiplier = 1.25 if is_original else 0.75
        cost_rows.append(
            {
                "cost_id": f"C-{title_id}",
                "title_id": title_id,
                "cost_type": "production" if is_original else "licensing",
                "cost_amount_usd": round(base_cost * original_multiplier * random.uniform(0.85, 1.15), 2),
                "source_system": "content_finance",
            }
        )
    return cost_rows


def build_marketing(seed: int) -> list[dict[str, object]]:
    random.seed(seed)
    rows: list[dict[str, object]] = []
    for title in TITLES:
        for region in REGIONS:
            spend = random.uniform(150000, 2500000)
            rows.append(
                {
                    "spend_id": f"MK-{title[0]}-{region[0]}",
                    "title_id": title[0],
                    "region_id": region[0],
                    "date_id": "2026-01-01",
                    "campaign_id": f"CMP-{title[0]}",
                    "channel": random.choice(["paid_social", "search", "out_of_home", "partner"]),
                    "spend_usd": round(spend, 2),
                    "attributed_starts": int(spend / random.uniform(8, 22)),
                    "source_system": "marketing_attribution",
                }
            )
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/generated")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--sessions-per-day", type=int, default=500)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output)

    write_csv(output_dir / "dim_title.csv", build_titles())
    write_csv(output_dir / "dim_region.csv", build_regions())
    write_csv(output_dir / "fact_viewing_session.csv", build_viewing_sessions(args.seed, args.days, args.sessions_per_day))
    write_csv(output_dir / "fact_title_cost.csv", build_costs(args.seed + 1))
    write_csv(output_dir / "fact_marketing_spend.csv", build_marketing(args.seed + 2))

    print(f"Wrote synthetic content intelligence data to {output_dir}")


if __name__ == "__main__":
    main()
