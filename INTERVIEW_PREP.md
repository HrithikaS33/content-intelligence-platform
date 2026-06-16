# Interview Prep

This project is designed for a Netflix-style L5 Data Engineer conversation. The strongest framing is: you built a platform that lets content, finance, marketing, and data science teams reason about the same content library through governed metrics.

## 60-Second Pitch

I built a Content Intelligence Platform for a streaming media business. The platform models viewing behavior, content costs, marketing spend, subscriber value, and launch metadata so teams can evaluate titles by engagement and ROI. It also includes a PySpark-style feature pipeline and a launch success model for unlaunched content. To make the metrics reusable, I added a registry-backed metric abstraction API with metric definitions, lineage, stakeholder domains, and prediction scoring. Finally, I added production-style data quality gates, workflow orchestration, tests, and a generated scorecard report.

## System Design Walkthrough

The system has six layers:

1. Source data: playback events, title metadata, content finance, marketing attribution, subscriber signals, and launch planning metadata.
2. Warehouse model: dimensions for title, region, and date; facts for viewing sessions, title costs, marketing spend, subscriber daily value, and launch prediction input.
3. Metric marts: SQL views aggregate session-level and cost-level data into engagement, completion, ROI, and cost-efficiency measures.
4. Metric registry: JSON contract defines metric ID, formula, grain, source tables, owner, domain, and certification status.
5. ML pipeline: Spark feature job converts unlaunched content metadata into model-ready features; a logistic regression model predicts launch success.
6. Serving and operations: FastAPI exposes metric definitions and launch scoring; quality checks and workflow orchestration make the project reproducible.

## Why This Design

The key design choice is separating source-specific data from stakeholder-facing metrics. Playback, finance, marketing, and launch planning systems all have different refresh patterns and ownership. The warehouse model preserves those source grains, while metric marts and the registry define reusable business concepts on top.

This is important because content teams should not need to know which playback table, marketing attribution field, or finance cost table powers a certified metric. They should consume `content_roi`, `engagement_score`, or `launch_success_probability` through a governed layer.

## Tradeoffs To Mention

- ROI attribution is hard. This project uses estimated attributed revenue for local demonstration. In production, ROI should use experimentation, causal attribution, or a finance-approved contribution model.
- The local workflow runner is intentionally lightweight. In production, it would map to Airflow, Dagster, or another managed orchestrator.
- The model artifact is JSON for transparency. A production platform would add MLflow or a model registry.
- Synthetic data makes the project runnable without proprietary data. The same contracts and checks would apply to real source tables.

## L5-Level Talking Points

- I preserved source grains instead of flattening everything into one wide table, because the teams that own playback, finance, marketing, and launch metadata operate on different cadences.
- I made metric definitions explicit and owned, which reduces metric drift across dashboards and notebooks.
- I added data quality gates before scorecard generation and model scoring, because bad facts or broken metric contracts should stop the pipeline.
- I used Spark for the launch feature pipeline because unlaunched metadata can be joined with historical title, market, talent, localization, and engagement features at large scale.
- I exposed the metric layer through an API so different consumers can use the same definitions from dashboards, notebooks, or services.

## Likely Questions

### How would this scale?

Partition viewing sessions by `date_id`, cluster by `title_id` and `region_id`, and store analytical tables in Iceberg or Delta. Daily engagement marts can be incremental, while ROI marts can refresh after finance and marketing close their reporting windows.

### How would you handle late-arriving playback events?

Use a rolling correction window. Reprocess recent partitions, publish metric snapshots, and track freshness/completeness checks so stakeholders know when a metric is final.

### How would you make ROI credible?

Separate observed engagement from causal value. I would partner with experimentation and finance teams to define incrementality, then use holdouts, causal attribution, or contribution models to estimate subscriber value.

### How would you monitor the model?

Compare predicted probabilities to actual 7-day and 28-day launch labels, monitor ROC-AUC and calibration by region, and track feature drift for similar-title engagement, marketing-to-budget ratio, talent index, and localization readiness.

### What would you build next?

I would add dbt models/tests, MLflow tracking, Airflow orchestration, and a dashboard for content scorecards by title, market, genre, and launch cohort.

## Demo Path

Use this order when showing the project:

1. Open `README.md` and explain the platform goal.
2. Show `sql/schema.sql` for the data model.
3. Show `data_contracts/metric_registry.json` for governed metric definitions.
4. Run `make workflow`.
5. Open `reports/content_scorecard.md`.
6. Show `src/content_intelligence/api_core.py` or `docs/api.md` for the abstraction layer.
7. Close with `RESUME_BULLETS.md`.
