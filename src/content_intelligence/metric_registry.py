from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class MetricDefinition:
    metric_id: str
    display_name: str
    stakeholder_domain: str
    grain: list[str]
    formula: str
    source_tables: list[str]
    owner: str
    certified: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class MetricRegistry:
    def __init__(self, metrics: Iterable[MetricDefinition]) -> None:
        self._metrics = {metric.metric_id: metric for metric in metrics}

    @classmethod
    def from_json(cls, registry_path: str | Path) -> "MetricRegistry":
        with Path(registry_path).open(encoding="utf-8") as registry_file:
            payload = json.load(registry_file)

        return cls(
            MetricDefinition(
                metric_id=item["metric_id"],
                display_name=item["display_name"],
                stakeholder_domain=item["stakeholder_domain"],
                grain=list(item["grain"]),
                formula=item["formula"],
                source_tables=list(item["source_tables"]),
                owner=item["owner"],
                certified=bool(item["certified"]),
            )
            for item in payload["metrics"]
        )

    def get(self, metric_id: str) -> MetricDefinition:
        return self._metrics[metric_id]

    def all(self) -> list[MetricDefinition]:
        return list(self._metrics.values())

    def by_domain(self, stakeholder_domain: str) -> list[MetricDefinition]:
        return [
            metric
            for metric in self._metrics.values()
            if metric.stakeholder_domain == stakeholder_domain
        ]

    def domains(self) -> list[str]:
        return sorted({metric.stakeholder_domain for metric in self._metrics.values()})

    def certified_metrics(self) -> list[MetricDefinition]:
        return [metric for metric in self._metrics.values() if metric.certified]

    def source_tables_for(self, metric_id: str) -> list[str]:
        return self.get(metric_id).source_tables
