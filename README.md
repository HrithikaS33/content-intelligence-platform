# Content Intelligence Platform

Data engineering project for evaluating streaming content by engagement, return on investment, and predicted launch success.

## Use Case

Content, finance, marketing, and data science teams need a shared way to compare a diverse content library. This project builds a governed data model and metric layer that turns source-specific viewing, spend, and launch metadata into business-facing measures such as engagement score, cost per engaged hour, ROI, and launch success probability.

## What This Demonstrates

- Dimensional data modeling for streaming content analytics.
- Engagement and ROI metric design with explicit formulas and ownership.
- Distributed feature engineering pattern for unlaunched content metadata.
- Launch success prediction with an inspectable model artifact.
- Metric abstraction API for stakeholder-facing metric discovery and lineage.
- Production data quality gates, workflow orchestration, and scorecard generation.

## Architecture

```mermaid
flowchart LR
    A[Viewing Events] --> D[Lakehouse Tables]
    B[Content Costs] --> D
    C[Marketing Spend] --> D
    E[Unlaunched Metadata] --> F[Spark Feature Pipeline]
    D --> G[Engagement + ROI Marts]
    F --> H[Launch Success Model]
    G --> I[Metric Registry]
    H --> I
    I --> J[Stakeholder Views]
```

## Components

| Component | Role |
|---|---|
| `sql/schema.sql` | Core warehouse entities for titles, regions, viewing, costs, marketing, subscribers, and launch metadata |
| `sql/content_metrics_views.sql` | Analytics views for engagement, ROI, and stakeholder-facing metric consumption |
| `data_contracts/metric_registry.json` | Semantic metric definitions with owners, grains, formulas, and source tables |
| `src/content_intelligence/metrics.py` | Reusable Python framework for engagement and ROI scoring |
| `src/content_intelligence/metric_registry.py` | Lightweight abstraction layer for discovering metrics by stakeholder domain |
| `src/content_intelligence/api_core.py` | Testable service layer for metric discovery, lineage, domains, and launch scoring |
| `src/content_intelligence/api.py` | FastAPI adapter for serving the metric abstraction layer |
| `src/content_intelligence/data_quality.py` | Production quality gate for generated data, metric contracts, and model artifact checks |
| `src/content_intelligence/build_scorecard.py` | Generates a stakeholder-facing title performance scorecard |
| `src/content_intelligence/generate_synthetic_data.py` | Synthetic content library and engagement data generator |
| `src/content_intelligence/generate_historical_launches.py` | Historical launch training data generator |
| `src/content_intelligence/train_launch_success_model.py` | No-dependency logistic regression trainer that writes an inspectable JSON model artifact |
| `src/content_intelligence/launch_success_model.py` | Launch success predictor that can use the trained JSON artifact or a heuristic fallback |
| `pipelines/pyspark_launch_feature_pipeline.py` | Distributed feature pipeline for unlaunched content metadata |
| `orchestration/content_intelligence_workflow.py` | Local workflow runner that sequences data generation, model training, quality checks, scorecard generation, and tests |
| `models/launch_success_model.json` | Trained launch success model artifact with coefficients, scaler values, and evaluation metrics |
| `reports/content_scorecard.md` | Generated executive-style scorecard for sample title performance |

## Data Model

The model separates stable business dimensions from high-volume fact tables:

| Table | Grain | Purpose |
|---|---|---|
| `dim_title` | One row per content title | Canonical title metadata across films, series, specials, and documentaries |
| `dim_region` | One row per country/market | Regional launch and performance analysis |
| `fact_viewing_session` | One row per playback session | Engagement, starts, completions, rewatching, and hours viewed |
| `fact_title_cost` | One row per title and cost type | Production, licensing, localization, and delivery costs |
| `fact_marketing_spend` | One row per title, region, campaign, date | Campaign spend and attribution inputs |
| `fact_subscriber_daily` | One row per member, title, date | Retention, acquisition, and churn contribution signals |
| `fact_launch_prediction_input` | One row per planned title launch | Pre-launch metadata for success prediction |

## Metric Layer

The metric registry makes source-specific data reusable through common definitions:

| Metric | Business Question |
|---|---|
| `engagement_score` | Which titles created deep member engagement? |
| `completion_rate` | Did members finish what they started? |
| `cost_per_engaged_hour` | How efficiently did spend convert into viewing? |
| `content_roi` | Did attributable value exceed content and marketing costs? |
| `launch_success_probability` | How likely is an unlaunched title to meet success thresholds? |

## Run Locally

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Quick path:

```bash
make workflow
```

Individual commands:

```bash
python3 -m unittest discover -s tests
python3 src/content_intelligence/run_demo.py
python3 src/content_intelligence/generate_synthetic_data.py --output data/generated
python3 src/content_intelligence/generate_historical_launches.py --output data/generated/historical_launches.csv
python3 src/content_intelligence/train_launch_success_model.py \
  --input data/generated/historical_launches.csv \
  --output models/launch_success_model.json
python3 src/content_intelligence/data_quality.py
python3 src/content_intelligence/build_scorecard.py
python3 orchestration/content_intelligence_workflow.py
```

The same commands are available through `make`:

```bash
make test
make demo
make quality
make scorecard
make workflow-plan
make workflow
```

Run the complete local workflow:

```bash
python3 orchestration/content_intelligence_workflow.py --run
```

Run the metric abstraction API after installing requirements:

```bash
uvicorn content_intelligence.api:app --app-dir src --reload
```

Core endpoints:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service status, available domains, and model artifact availability |
| `GET /metrics` | All metric definitions, optionally filtered by domain or certification |
| `GET /metrics/{metric_id}` | One governed metric definition |
| `GET /metrics/{metric_id}/lineage` | Source tables, owner, grain, and formula |
| `GET /domains` | Stakeholder domains and metric counts |
| `GET /domains/{stakeholder_domain}` | Metrics for a specific stakeholder domain |
| `POST /predict-launch-success` | Launch success score using the trained model artifact |

The Spark feature pipeline is designed for distributed execution:

```bash
spark-submit pipelines/pyspark_launch_feature_pipeline.py \
  --metadata-path data/sample/unlaunched_content.json \
  --output-path data/generated/launch_features
```

## Interview Talking Points

- Designed a dimensional data model that separates title, region, viewing, cost, marketing, and subscriber-retention signals.
- Built a metric abstraction layer so stakeholders consume governed metrics instead of rewriting source-specific logic.
- Added a FastAPI service for metric discovery, metric lineage, stakeholder domains, and launch success scoring.
- Implemented reusable engagement and ROI scoring with explicit weighting, normalization, and cost attribution.
- Implemented a distributed Spark pipeline pattern for pre-launch content metadata and ML feature generation.
- Trained a launch success logistic regression model without external dependencies and stored an inspectable JSON artifact.
- Evaluated the launch model on a held-out test set: `accuracy=0.70`, `precision=0.7193`, `recall=0.7455`, `roc_auc=0.7293`.
- Added production quality checks for duplicates, valid ranges, non-negative costs, metric registry contracts, foreign keys, and model artifact thresholds.
- Added a local workflow runner and generated scorecard report to show how the platform would be operated.
- Added unit tests around metric behavior to show production-style data engineering discipline.

## Portfolio Materials

| File | Purpose |
|---|---|
| `PROJECT_GUIDE.md` | Plain-English guide for what the project does and how to use it |
| `INTERVIEW_PREP.md` | System-design narrative, tradeoffs, and likely interview questions |
| `RESUME_BULLETS.md` | Resume-ready bullets at different detail levels |
| `GITHUB_RELEASE_CHECKLIST.md` | Publishing checklist for turning this folder into a standalone GitHub repo |
| `docs/operations.md` | Production runbook for quality checks, incremental processing, and monitoring |

## Stack

Python · SQL · PySpark · FastAPI · dbt-style marts · Lakehouse modeling · Metric registry · Logistic regression · ML feature engineering · Data quality tests · Workflow orchestration
