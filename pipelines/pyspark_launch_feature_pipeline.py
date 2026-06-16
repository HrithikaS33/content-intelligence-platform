from __future__ import annotations

import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def build_launch_features(metadata_path: str, output_path: str) -> None:
    spark = (
        SparkSession.builder.appName("content-launch-feature-pipeline")
        .config("spark.sql.shuffle.partitions", "64")
        .getOrCreate()
    )

    metadata = spark.read.option("multiline", "true").json(metadata_path)

    features = (
        metadata.withColumn(
            "marketing_to_budget_ratio",
            F.when(F.col("budget_usd") > 0, F.col("marketing_commitment_usd") / F.col("budget_usd")).otherwise(F.lit(0.0)),
        )
        .withColumn(
            "prelaunch_signal_score",
            0.20 * F.col("genre_popularity_index")
            + 0.18 * F.col("talent_popularity_index")
            + 0.26 * F.col("similar_title_engagement_score")
            + 0.14 * F.col("localization_readiness_score")
            + 0.12 * F.col("seasonality_index")
            + 0.10 * F.least(F.col("marketing_to_budget_ratio") / F.lit(0.25), F.lit(1.0)),
        )
        .withColumn("feature_generated_at", F.current_timestamp())
        .select(
            "title_id",
            "title_name",
            "content_type",
            "primary_genre",
            "region_id",
            "market_tier",
            "planned_launch_date",
            "budget_usd",
            "marketing_commitment_usd",
            "genre_popularity_index",
            "talent_popularity_index",
            "similar_title_engagement_score",
            "localization_readiness_score",
            "seasonality_index",
            "marketing_to_budget_ratio",
            "prelaunch_signal_score",
            "feature_generated_at",
        )
    )

    features.write.mode("overwrite").partitionBy("planned_launch_date").parquet(output_path)
    spark.stop()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--metadata-path", required=True)
    parser.add_argument("--output-path", required=True)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build_launch_features(args.metadata_path, args.output_path)
