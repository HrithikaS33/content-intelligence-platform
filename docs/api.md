# Metric Abstraction API

The API exposes governed metric definitions and launch success scoring without requiring consumers to know source table details.

## Run

```bash
uvicorn content_intelligence.api:app --app-dir src --reload
```

## Endpoints

| Endpoint | Description |
|---|---|
| `GET /health` | Returns service health, metric count, stakeholder domains, and model artifact status |
| `GET /metrics` | Lists all metric definitions |
| `GET /metrics?stakeholder_domain=finance&certified=true` | Filters metrics by stakeholder domain and certification |
| `GET /metrics/content_roi` | Returns one metric definition |
| `GET /metrics/content_roi/lineage` | Returns formula, owner, grain, and source tables for one metric |
| `GET /domains` | Lists stakeholder domains |
| `GET /domains/content_strategy` | Lists metrics owned by one domain |
| `POST /predict-launch-success` | Scores unlaunched content using the trained launch model |

## Example Prediction Request

```json
{
  "title_id": "T9001",
  "region_id": "US",
  "planned_launch_date": "2026-10-03",
  "budget_usd": 82000000,
  "marketing_commitment_usd": 18000000,
  "genre_popularity_index": 0.82,
  "talent_popularity_index": 0.74,
  "similar_title_engagement_score": 0.79,
  "localization_readiness_score": 0.93,
  "seasonality_index": 0.88
}
```

## Example Prediction Response

```json
{
  "title_id": "T9001",
  "region_id": "US",
  "planned_launch_date": "2026-10-03",
  "launch_success_probability": 0.8497,
  "success_band": "high_confidence",
  "model_version": "trained_logistic_regression"
}
```
