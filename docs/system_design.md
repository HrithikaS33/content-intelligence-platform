# System Design

## Problem

A streaming content library has many stakeholders and many source systems. The same title may be evaluated by viewing engagement, completion, retention, acquisition, marketing efficiency, regional performance, or launch success. Without a shared metric layer, teams recreate definitions and produce conflicting results.

## Goals

- Evaluate launched content by engagement and return on investment.
- Predict launch success for unlaunched content using metadata and historical signals.
- Provide governed metric definitions that are reusable across stakeholders.
- Add production controls for data quality, model quality, and workflow repeatability.

## Non-Goals

- Real subscriber attribution from private production data.
- Real-time streaming infrastructure.
- A production model registry.
- A full dashboarding stack.

## Logical Architecture

```mermaid
flowchart TD
    A[Playback Events] --> B[Raw Lakehouse Tables]
    C[Content Finance] --> B
    D[Marketing Attribution] --> B
    E[Subscriber Signals] --> B
    F[Launch Planning Metadata] --> B
    B --> G[Dimensional Warehouse Model]
    G --> H[Engagement and ROI Marts]
    F --> I[Spark Launch Feature Pipeline]
    I --> J[Launch Success Model]
    H --> K[Metric Registry]
    J --> K
    K --> L[FastAPI Metric Abstraction Layer]
    L --> M[Dashboards, Notebooks, Apps]
    G --> N[Data Quality Gates]
    J --> N
```

## Data Modeling

The warehouse uses dimensions for stable business entities and fact tables for source-specific events:

- `dim_title`: canonical title metadata.
- `dim_region`: market and regional metadata.
- `dim_date`: calendar analysis.
- `fact_viewing_session`: playback behavior at session grain.
- `fact_title_cost`: production, licensing, localization, and delivery costs.
- `fact_marketing_spend`: campaign spend by title, region, and date.
- `fact_subscriber_daily`: subscriber value and retention signals.
- `fact_launch_prediction_input`: pre-launch metadata for model scoring.

This preserves detailed source grains while allowing governed aggregate marts.

## Metric Abstraction

The metric registry stores:

- Metric ID.
- Display name.
- Stakeholder domain.
- Grain.
- Formula.
- Source tables.
- Owner.
- Certification status.

The API exposes the registry through endpoints for metric discovery, domain lookup, lineage, and launch success scoring.

## ML Pipeline

The Spark pipeline generates pre-launch features:

- Genre popularity.
- Talent popularity.
- Similar-title engagement.
- Localization readiness.
- Seasonality.
- Marketing-to-budget ratio.

The model produces:

- `launch_success_probability`
- `success_band`
- `model_version`

The trained artifact includes feature columns, coefficients, scaler statistics, threshold, and evaluation metrics.

## Quality Controls

The quality gate validates:

- Required files.
- Unique title, region, and session keys.
- Valid completion and launch feature ranges.
- Non-negative viewing minutes, costs, budgets, and marketing spend.
- Foreign-key consistency.
- Metric registry contract shape.
- Model artifact shape and ROC-AUC threshold.

## Production Extensions

- Use Airflow or Dagster for orchestration.
- Store analytical tables in Iceberg or Delta.
- Add dbt models, tests, exposures, and docs.
- Add MLflow for experiment tracking and model registry.
- Add streaming ingestion for playback events.
- Add a BI dashboard for title and market scorecards.
- Add causal attribution or experimentation for finance-approved ROI.
