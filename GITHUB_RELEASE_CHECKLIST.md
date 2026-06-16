# GitHub Release Checklist

Use this when publishing the project as a standalone GitHub repository.

## Repository Setup

- Repository name: `content-intelligence-platform`
- Description: `Streaming content analytics platform for engagement, ROI, metric abstraction, and launch success prediction.`
- Visibility: public, if you want recruiters and interviewers to view it.
- Topics: `data-engineering`, `analytics-engineering`, `pyspark`, `fastapi`, `machine-learning`, `metric-layer`, `lakehouse`, `portfolio-project`

## Before Publishing

Run:

```bash
make workflow
make quality
make test
```

Expected results:

- Workflow completes successfully.
- Data quality summary shows `36 passed` and `0 failed`.
- Test suite shows `17 tests OK`.
- `reports/content_scorecard.md` is generated.

## Files To Keep

- `README.md`
- `PROJECT_GUIDE.md`
- `RESUME_BULLETS.md`
- `INTERVIEW_PREP.md`
- `Makefile`
- `pyproject.toml`
- `requirements.txt`
- `sql/`
- `src/`
- `tests/`
- `pipelines/`
- `orchestration/`
- `docs/`
- `data/sample/`
- `data/generated/`
- `data_contracts/`
- `models/`
- `reports/`

## GitHub README Pitch

Lead with:

> A Netflix-style content intelligence platform that evaluates streaming titles by engagement and ROI, predicts launch success for unlaunched content, and exposes governed metric definitions through an API.

Then emphasize:

- Dimensional data modeling.
- Metric abstraction and governance.
- Distributed feature pipeline.
- Model training and prediction artifact.
- Production data quality checks.
- Workflow orchestration.

## Suggested Commit Message

```text
Build content intelligence platform portfolio project
```

## Suggested Resume Link Text

```text
Content Intelligence Platform - Streaming analytics, ROI modeling, PySpark feature pipeline, and metric abstraction API
```
