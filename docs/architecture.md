# Architecture Notes

## Design Goal

The platform converts many source-specific content signals into a small set of governed business metrics. The core idea is to keep raw event detail available while giving stakeholders a semantic layer they can trust.

## Data Flow

1. Playback, finance, marketing, subscriber, and launch-planning systems land into raw lakehouse tables.
2. SQL marts standardize grains for title-day-region engagement and title-level ROI.
3. The metric registry declares certified metric formulas, source ownership, and stakeholder domains.
4. Unlaunched content metadata flows through a Spark feature pipeline.
5. The launch model emits a success probability, model version, and success band for greenlight, launch, and marketing planning workflows.
6. The FastAPI abstraction layer exposes metric discovery, lineage, domains, and launch scoring to downstream consumers.

## Modeling Choices

- `fact_viewing_session` stays at session grain to preserve flexibility for completion, rewatch, device, and member-level retention analysis.
- Costs and marketing are separate fact tables because content finance and campaign attribution follow different ownership and refresh cadences.
- Subscriber revenue is represented as an attributable signal, not as a claim that one title caused all revenue. In an interview, call out that production systems would need experimentation or causal attribution.
- The metric registry is intentionally separate from SQL so finance, content strategy, and data science can consume the same definitions through APIs, dashboards, or notebooks.

## Scale Considerations

- Partition high-volume event tables by `date_id` and optionally cluster by `title_id` and `region_id`.
- Store marts in a lakehouse table format such as Iceberg or Delta for schema evolution, reproducible snapshots, and multi-engine access.
- Use Spark for feature generation and backfills; use streaming ingestion for playback events if near-real-time scorecards are required.
- Store model artifacts as JSON for transparent feature definitions, coefficients, scaler values, and evaluation metrics.
- Add data quality checks for null keys, duplicate sessions, valid completion ranges, non-negative costs, and freshness SLAs.

## Future Extensions

- Add dbt exposures and tests around certified metrics.
- Add MLflow tracking and model registry integration.
- Add model monitoring for prediction drift after launch outcomes are known.
- Add a FastAPI service for metric discovery and launch-success scoring.
