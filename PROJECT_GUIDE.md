# Project Guide

This project is a GitHub-ready portfolio system for a Netflix-style L5 Data Engineer role. It is designed to show that you can model business-critical data, build pipelines, define governed metrics, support ML use cases, and think about production quality.

## What You Built

You built a Content Intelligence Platform for a streaming company.

The platform answers three questions:

1. Which titles are deeply engaging members?
2. Which titles generate good return on investment?
3. Which unlaunched titles are likely to succeed?

It does this with:

- A warehouse data model for titles, regions, viewing sessions, costs, marketing spend, and launch metadata.
- A metric framework for engagement, ROI, cost per engaged hour, and launch success.
- A Spark-style feature pipeline for unlaunched content metadata.
- A trained launch success model artifact.
- A metric abstraction API for stakeholders.
- Production checks for data quality, model quality, and metric contracts.
- A generated content scorecard report.

## How To Run It

From the project folder:

```bash
cd /Users/hriythikashakelli/Documents/RESUME/github_profile_package/content-intelligence-platform
```

Run tests:

```bash
python3 -m unittest discover -s tests
```

Run the demo:

```bash
python3 src/content_intelligence/run_demo.py
```

Run the production quality gate:

```bash
python3 src/content_intelligence/data_quality.py
```

Generate the scorecard report:

```bash
python3 src/content_intelligence/build_scorecard.py
```

View the workflow plan:

```bash
python3 orchestration/content_intelligence_workflow.py
```

Run the whole local workflow:

```bash
python3 orchestration/content_intelligence_workflow.py --run
```

## What To Put On GitHub

Use this project as a standalone repository named something like:

```text
content-intelligence-platform
```

The README should be the landing page. The important files for reviewers are:

- `README.md`: what the project does and how to run it.
- `PROJECT_GUIDE.md`: plain-English explanation of the project.
- `sql/schema.sql`: warehouse data model.
- `sql/content_metrics_views.sql`: metric marts.
- `src/content_intelligence/metrics.py`: engagement and ROI framework.
- `src/content_intelligence/train_launch_success_model.py`: model training.
- `pipelines/pyspark_launch_feature_pipeline.py`: distributed feature pipeline.
- `src/content_intelligence/api.py`: metric abstraction API.
- `src/content_intelligence/data_quality.py`: production validation checks.
- `orchestration/content_intelligence_workflow.py`: pipeline workflow.
- `reports/content_scorecard.md`: generated stakeholder report.
- `RESUME_BULLETS.md`: resume-ready project descriptions.
- `INTERVIEW_PREP.md`: system design explanation and interview Q&A.
- `GITHUB_RELEASE_CHECKLIST.md`: publishing checklist.

## How To Explain It In Interviews

Start with the business problem:

> Streaming companies have many teams looking at the same content library through different source systems. Content strategy cares about engagement, finance cares about ROI, marketing cares about launch spend, and data science cares about predicting future performance. I built a platform that creates a shared, governed view of those metrics.

Then explain the architecture:

> I modeled titles, regions, viewing sessions, costs, marketing spend, subscribers, and launch metadata separately so each source can evolve independently. I then built metric marts and a registry-backed abstraction layer so stakeholders can consume certified metrics without copying SQL logic.

Then explain the ML/data pipeline:

> For unlaunched content, I built a Spark feature pipeline that transforms metadata into model-ready features. A logistic regression model predicts launch success probability and writes an inspectable model artifact with coefficients, scaler values, and evaluation metrics.

Then explain production thinking:

> I added data quality checks for duplicates, valid ranges, non-negative costs, metric registry contracts, and model AUC thresholds. I also added orchestration and a scorecard report to show how the platform would be operated.

## Resume Bullet

Built a content intelligence platform for streaming analytics, modeling playback, content cost, marketing spend, and launch metadata to evaluate engagement, content ROI, and launch success probability using Python, SQL, PySpark, a metric abstraction API, and production data quality checks.

## What To Build Next

The project is strong enough for GitHub now. Optional upgrades:

- Add a Streamlit dashboard.
- Add Airflow or Dagster if you want a real orchestrator dependency.
- Add dbt models and tests.
- Add MLflow model tracking.
- Add Docker for one-command startup.
