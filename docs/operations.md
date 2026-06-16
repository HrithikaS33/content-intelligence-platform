# Operations Runbook

This document describes how the platform would run in a production data environment.

## Local Workflow

```bash
python3 orchestration/content_intelligence_workflow.py --run
```

The workflow performs:

1. Generate sample engagement, cost, and marketing data.
2. Generate historical launch training data.
3. Train the launch success model.
4. Run data quality checks.
5. Generate the content scorecard.
6. Run the unit test suite.

## Data Quality Gates

The quality gate is implemented in `src/content_intelligence/data_quality.py`.

Checks include:

- Required data files exist.
- Title and region dimension keys are unique.
- Viewing session IDs are unique.
- Completion rates are between `0` and `1`.
- Viewing minutes, costs, budgets, and marketing spend are non-negative.
- Fact table title and region keys map to known dimensions.
- Metric registry definitions include required fields.
- Metric registry IDs are unique.
- Launch model artifact contains required metadata.
- Launch model ROC-AUC meets the minimum threshold.

## Incremental Processing Strategy

For a real streaming platform:

- Partition viewing sessions by `date_id`.
- Cluster or sort large tables by `title_id` and `region_id`.
- Process late-arriving playback events with a rolling correction window.
- Recompute daily engagement marts incrementally.
- Recompute title-level ROI after finance and marketing spend closes for the day.
- Snapshot certified metric definitions when dashboard or model outputs are published.

## Model Monitoring

Once launched titles have actual outcomes:

- Compare predicted launch success probability to actual 7-day and 28-day success labels.
- Track ROC-AUC, precision, recall, calibration, and false positives by region.
- Monitor feature drift for genre popularity, similar-title engagement, talent index, and marketing-to-budget ratio.
- Retrain when model quality drops below the agreed threshold or when content strategy changes materially.

## Ownership

| Area | Owner |
|---|---|
| Metric registry | Content Data Platform |
| ROI definitions | Content Finance Analytics |
| Launch model | Content ML Platform |
| Playback event quality | Playback Data Engineering |
| Marketing attribution | Growth Analytics |

## Production Tradeoffs

- ROI in this demo uses estimated attributed revenue. In production, this should be backed by experimentation, causal attribution, or a finance-approved contribution model.
- The local workflow uses a lightweight orchestrator. In production, the same tasks would run in Airflow, Dagster, or another managed workflow engine.
- The model artifact is JSON for transparency. A production platform would likely add MLflow or a model registry.
