from __future__ import annotations

from pathlib import Path
from typing import Any

from content_intelligence.api_core import (
    DEFAULT_MODEL_ARTIFACT_PATH,
    DEFAULT_REGISTRY_PATH,
    DomainNotFoundError,
    MetricAbstractionService,
    MetricNotFoundError,
)

try:
    from fastapi import FastAPI, HTTPException, Query
    from pydantic import BaseModel, Field
except ImportError:  # pragma: no cover - exercised only when API dependencies are absent.
    FastAPI = None
    HTTPException = None
    Query = None
    BaseModel = object

    def Field(default: Any = None, **_: Any) -> Any:
        return default


class LaunchPredictionRequest(BaseModel):
    title_id: str | None = None
    region_id: str | None = None
    planned_launch_date: str | None = None
    budget_usd: float = Field(..., ge=0)
    marketing_commitment_usd: float = Field(..., ge=0)
    genre_popularity_index: float = Field(..., ge=0, le=1)
    talent_popularity_index: float = Field(..., ge=0, le=1)
    similar_title_engagement_score: float = Field(..., ge=0, le=1)
    localization_readiness_score: float = Field(..., ge=0, le=1)
    seasonality_index: float = Field(..., ge=0, le=1)


def create_app(
    registry_path: str | Path = DEFAULT_REGISTRY_PATH,
    model_artifact_path: str | Path = DEFAULT_MODEL_ARTIFACT_PATH,
) -> Any:
    if FastAPI is None:
        raise RuntimeError("FastAPI is not installed. Install project requirements to run the API.")

    service = MetricAbstractionService(
        registry_path=registry_path,
        model_artifact_path=model_artifact_path,
    )
    app = FastAPI(
        title="Content Intelligence Metric API",
        version="0.3.0",
        description="Metric abstraction and launch-success scoring API for the Content Intelligence Platform.",
    )

    @app.get("/health")
    def health() -> dict[str, Any]:
        return service.health()

    @app.get("/metrics")
    def list_metrics(
        stakeholder_domain: str | None = None,
        certified: bool | None = Query(default=None),
    ) -> list[dict[str, object]]:
        return service.list_metrics(stakeholder_domain=stakeholder_domain, certified=certified)

    @app.get("/metrics/{metric_id}")
    def get_metric(metric_id: str) -> dict[str, object]:
        try:
            return service.get_metric(metric_id)
        except MetricNotFoundError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown metric: {metric_id}") from exc

    @app.get("/metrics/{metric_id}/lineage")
    def metric_lineage(metric_id: str) -> dict[str, object]:
        try:
            return service.metric_lineage(metric_id)
        except MetricNotFoundError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown metric: {metric_id}") from exc

    @app.get("/domains")
    def list_domains() -> list[dict[str, object]]:
        return service.list_domains()

    @app.get("/domains/{stakeholder_domain}")
    def get_domain(stakeholder_domain: str) -> dict[str, object]:
        try:
            return service.get_domain(stakeholder_domain)
        except DomainNotFoundError as exc:
            raise HTTPException(status_code=404, detail=f"Unknown domain: {stakeholder_domain}") from exc

    @app.post("/predict-launch-success")
    def predict_launch_success_endpoint(request: LaunchPredictionRequest) -> dict[str, object]:
        payload = request.model_dump() if hasattr(request, "model_dump") else request.dict()
        return service.predict_launch(payload)

    return app


app = create_app() if FastAPI is not None else None
