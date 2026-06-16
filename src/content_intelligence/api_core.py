from __future__ import annotations

from pathlib import Path
from typing import Any

from content_intelligence.launch_success_model import predict_launch_success
from content_intelligence.metric_registry import MetricDefinition, MetricRegistry


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY_PATH = PROJECT_ROOT / "data_contracts" / "metric_registry.json"
DEFAULT_MODEL_ARTIFACT_PATH = PROJECT_ROOT / "models" / "launch_success_model.json"


class MetricNotFoundError(KeyError):
    pass


class DomainNotFoundError(KeyError):
    pass


class MetricAbstractionService:
    def __init__(
        self,
        registry_path: str | Path = DEFAULT_REGISTRY_PATH,
        model_artifact_path: str | Path = DEFAULT_MODEL_ARTIFACT_PATH,
    ) -> None:
        self.registry_path = Path(registry_path)
        self.model_artifact_path = Path(model_artifact_path)
        self.registry = MetricRegistry.from_json(self.registry_path)

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "metric_count": len(self.registry.all()),
            "domains": self.registry.domains(),
            "model_artifact_available": self.model_artifact_path.exists(),
        }

    def list_metrics(
        self,
        stakeholder_domain: str | None = None,
        certified: bool | None = None,
    ) -> list[dict[str, object]]:
        metrics = self.registry.all()

        if stakeholder_domain:
            metrics = [
                metric
                for metric in metrics
                if metric.stakeholder_domain == stakeholder_domain
            ]

        if certified is not None:
            metrics = [metric for metric in metrics if metric.certified is certified]

        return [self._metric_response(metric) for metric in sorted(metrics, key=lambda item: item.metric_id)]

    def get_metric(self, metric_id: str) -> dict[str, object]:
        try:
            metric = self.registry.get(metric_id)
        except KeyError as exc:
            raise MetricNotFoundError(metric_id) from exc

        return self._metric_response(metric)

    def list_domains(self) -> list[dict[str, object]]:
        domains: list[dict[str, object]] = []

        for domain in self.registry.domains():
            metrics = self.registry.by_domain(domain)
            domains.append(
                {
                    "stakeholder_domain": domain,
                    "metric_count": len(metrics),
                    "certified_metric_count": sum(1 for metric in metrics if metric.certified),
                }
            )

        return domains

    def get_domain(self, stakeholder_domain: str) -> dict[str, object]:
        metrics = self.registry.by_domain(stakeholder_domain)
        if not metrics:
            raise DomainNotFoundError(stakeholder_domain)

        return {
            "stakeholder_domain": stakeholder_domain,
            "metric_count": len(metrics),
            "metrics": [self._metric_response(metric) for metric in sorted(metrics, key=lambda item: item.metric_id)],
        }

    def metric_lineage(self, metric_id: str) -> dict[str, object]:
        metric = self.get_metric(metric_id)
        return {
            "metric_id": metric["metric_id"],
            "display_name": metric["display_name"],
            "owner": metric["owner"],
            "grain": metric["grain"],
            "source_tables": metric["source_tables"],
            "formula": metric["formula"],
            "certified": metric["certified"],
        }

    def predict_launch(self, payload: dict[str, Any]) -> dict[str, object]:
        prediction = predict_launch_success(payload, model_artifact_path=self.model_artifact_path)
        response = {
            "title_id": payload.get("title_id"),
            "region_id": payload.get("region_id"),
            "planned_launch_date": payload.get("planned_launch_date"),
        }
        response.update(prediction)
        return response

    def _metric_response(self, metric: MetricDefinition) -> dict[str, object]:
        response = metric.to_dict()
        response["lineage_url"] = f"/metrics/{metric.metric_id}/lineage"
        return response
