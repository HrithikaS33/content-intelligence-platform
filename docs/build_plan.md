# Step-by-Step Build Plan

## Phase 1: Content ROI and Engagement Model

Goal: prove that the platform can turn raw playback, cost, marketing, and subscriber signals into governed business metrics.

Deliverables:

- Dimensional warehouse schema for titles, regions, dates, viewing sessions, costs, marketing, and subscriber value.
- SQL marts for daily title engagement and title-level ROI.
- Python metric framework for engagement score, ROI, revenue-to-cost ratio, and cost per engaged hour.
- Metric registry with certified definitions and stakeholder ownership.
- Unit tests for metric correctness.

Status: complete in this first project slice.

## Phase 2: Distributed Launch Prediction Pipeline

Goal: ingest metadata from unlaunched content and produce model-ready features at scale.

Deliverables:

- Spark job for pre-launch metadata feature generation.
- Feature table partitioned by planned launch date.
- Baseline launch success model with probability and success band.
- Historical launch training data generator.
- Logistic regression trainer that exports a JSON model artifact.
- Backfill pattern for historical launches once labels are available.

Status: implemented with a no-dependency logistic regression trainer and model artifact. Current held-out metrics are `accuracy=0.70`, `precision=0.7193`, `recall=0.7455`, and `roc_auc=0.7293`.

Next implementation step:

- Add MLflow experiment tracking if you want this to read more like a production ML platform.
- Add model monitoring once predicted launches have actual 28-day outcomes.

## Phase 3: Metric Abstraction Layer

Goal: let stakeholders consume metrics without rewriting source-system logic.

Deliverables:

- Registry-backed API for metric discovery.
- Stakeholder domain endpoints for finance, content strategy, marketing, and data science.
- Metric lineage endpoints with source tables, owner, grain, and formulas.
- Launch success scoring endpoint that reuses the trained model artifact.
- Data quality checks that enforce certified metric contracts.
- Documentation for each metric's formula, owner, grain, and source tables.

Status: API service layer and FastAPI adapter implemented.

Next implementation step:

- Add data quality checks that enforce the certified metric contracts.
- Add a simple dashboard or notebook showing scorecards by title and market.

## Phase 4: Production Signals

Goal: make the project feel senior and systems-oriented.

Deliverables:

- Local workflow orchestration with task sequencing.
- Data quality checks for duplicate sessions, non-negative costs, valid completion rates, metric registry contracts, foreign keys, and model artifact thresholds.
- Incremental processing strategy for playback events.
- Partitioning and table maintenance notes for lakehouse tables.
- Model monitoring plan for predicted versus actual launch outcomes.
- Generated stakeholder scorecard.
- Plain-English project guide for GitHub, resume, and interviews.

Status: implemented with `data_quality.py`, `content_intelligence_workflow.py`, `build_scorecard.py`, `PROJECT_GUIDE.md`, and `docs/operations.md`.

## Resume Bullets

- Built a content intelligence data platform that modeled playback, cost, marketing, and subscriber signals to evaluate streaming titles by engagement and ROI.
- Designed a semantic metric registry with certified definitions, source ownership, stakeholder domains, grains, and formulas for finance, content strategy, and data science consumers.
- Implemented a Spark-based feature pipeline for unlaunched content metadata and a baseline launch success scoring model.
- Added tested Python metric utilities for engagement score, content ROI, cost per engaged hour, and launch success bands.
- Added production data quality gates, workflow orchestration, a metric abstraction API, and a generated executive scorecard.

## Interview Narrative

Start with the business problem: a large streaming catalog creates fragmented metrics across playback, finance, marketing, and regional teams.

Then explain the engineering choice: use a dimensional model for stable analytics, Spark for scalable feature generation, and a semantic registry so metric definitions are discoverable and governed.

Close with tradeoffs: ROI attribution requires causal methods or experimentation in production; this project uses attributable revenue as a practical portfolio approximation and calls out where a real platform would add incrementality modeling.
