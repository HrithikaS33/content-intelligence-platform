from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "generated"
DEFAULT_REGISTRY_PATH = PROJECT_ROOT / "data_contracts" / "metric_registry.json"
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "launch_success_model.json"


@dataclass(frozen=True)
class QualityCheckResult:
    check_name: str
    passed: bool
    severity: str
    details: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _pass(check_name: str, details: str) -> QualityCheckResult:
    return QualityCheckResult(check_name=check_name, passed=True, severity="info", details=details)


def _fail(check_name: str, details: str, severity: str = "error") -> QualityCheckResult:
    return QualityCheckResult(check_name=check_name, passed=False, severity=severity, details=details)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def _required_columns(rows: list[dict[str, str]], columns: set[str]) -> set[str]:
    if not rows:
        return columns

    return columns - set(rows[0].keys())


def _is_float(value: str) -> bool:
    try:
        float(value)
    except ValueError:
        return False
    return True


def _check_file_exists(path: Path, label: str) -> QualityCheckResult:
    if path.exists():
        return _pass(f"{label}_exists", f"{path.name} is present")
    return _fail(f"{label}_exists", f"Missing required file: {path}")


def _check_unique_key(rows: list[dict[str, str]], key: str, label: str) -> QualityCheckResult:
    values = [row.get(key, "") for row in rows]
    duplicate_count = len(values) - len(set(values))
    if duplicate_count == 0:
        return _pass(f"{label}_{key}_unique", f"{len(values)} values are unique")
    return _fail(f"{label}_{key}_unique", f"Found {duplicate_count} duplicate {key} values")


def _check_numeric_range(
    rows: list[dict[str, str]],
    column: str,
    lower: float,
    upper: float,
    label: str,
) -> QualityCheckResult:
    invalid_count = 0
    for row in rows:
        value = row.get(column, "")
        if not _is_float(value) or not lower <= float(value) <= upper:
            invalid_count += 1

    if invalid_count == 0:
        return _pass(f"{label}_{column}_range", f"All {column} values are between {lower} and {upper}")
    return _fail(f"{label}_{column}_range", f"Found {invalid_count} invalid {column} values")


def _check_non_negative(rows: list[dict[str, str]], column: str, label: str) -> QualityCheckResult:
    invalid_count = 0
    for row in rows:
        value = row.get(column, "")
        if not _is_float(value) or float(value) < 0:
            invalid_count += 1

    if invalid_count == 0:
        return _pass(f"{label}_{column}_non_negative", f"All {column} values are non-negative")
    return _fail(f"{label}_{column}_non_negative", f"Found {invalid_count} negative or invalid {column} values")


def _check_required_columns(rows: list[dict[str, str]], columns: set[str], label: str) -> QualityCheckResult:
    missing = _required_columns(rows, columns)
    if not missing:
        return _pass(f"{label}_required_columns", f"All required columns are present")
    return _fail(f"{label}_required_columns", f"Missing columns: {', '.join(sorted(missing))}")


def _check_foreign_keys(
    rows: list[dict[str, str]],
    column: str,
    valid_values: set[str],
    label: str,
) -> QualityCheckResult:
    invalid_count = sum(1 for row in rows if row.get(column) not in valid_values)
    if invalid_count == 0:
        return _pass(f"{label}_{column}_foreign_key", f"All {column} values map to a known dimension")
    return _fail(f"{label}_{column}_foreign_key", f"Found {invalid_count} unknown {column} values")


def validate_generated_data(data_dir: Path = DEFAULT_DATA_DIR) -> list[QualityCheckResult]:
    results: list[QualityCheckResult] = []
    required_files = {
        "dim_title": data_dir / "dim_title.csv",
        "dim_region": data_dir / "dim_region.csv",
        "fact_viewing_session": data_dir / "fact_viewing_session.csv",
        "fact_title_cost": data_dir / "fact_title_cost.csv",
        "fact_marketing_spend": data_dir / "fact_marketing_spend.csv",
        "historical_launches": data_dir / "historical_launches.csv",
    }

    for label, path in required_files.items():
        results.append(_check_file_exists(path, label))

    if any(not result.passed for result in results):
        return results

    titles = _read_csv(required_files["dim_title"])
    regions = _read_csv(required_files["dim_region"])
    sessions = _read_csv(required_files["fact_viewing_session"])
    costs = _read_csv(required_files["fact_title_cost"])
    marketing = _read_csv(required_files["fact_marketing_spend"])
    launches = _read_csv(required_files["historical_launches"])

    title_ids = {row["title_id"] for row in titles}
    region_ids = {row["region_id"] for row in regions}

    results.extend(
        [
            _check_required_columns(titles, {"title_id", "title_name", "content_type", "primary_genre"}, "dim_title"),
            _check_unique_key(titles, "title_id", "dim_title"),
            _check_required_columns(regions, {"region_id", "region_name", "market_tier"}, "dim_region"),
            _check_unique_key(regions, "region_id", "dim_region"),
            _check_required_columns(
                sessions,
                {"session_id", "title_id", "region_id", "member_id", "minutes_viewed", "percent_completed"},
                "fact_viewing_session",
            ),
            _check_unique_key(sessions, "session_id", "fact_viewing_session"),
            _check_numeric_range(sessions, "percent_completed", 0.0, 1.0, "fact_viewing_session"),
            _check_non_negative(sessions, "minutes_viewed", "fact_viewing_session"),
            _check_foreign_keys(sessions, "title_id", title_ids, "fact_viewing_session"),
            _check_foreign_keys(sessions, "region_id", region_ids, "fact_viewing_session"),
            _check_non_negative(costs, "cost_amount_usd", "fact_title_cost"),
            _check_foreign_keys(costs, "title_id", title_ids, "fact_title_cost"),
            _check_non_negative(marketing, "spend_usd", "fact_marketing_spend"),
            _check_foreign_keys(marketing, "title_id", title_ids, "fact_marketing_spend"),
            _check_foreign_keys(marketing, "region_id", region_ids, "fact_marketing_spend"),
            _check_numeric_range(launches, "genre_popularity_index", 0.0, 1.0, "historical_launches"),
            _check_numeric_range(launches, "talent_popularity_index", 0.0, 1.0, "historical_launches"),
            _check_numeric_range(launches, "similar_title_engagement_score", 0.0, 1.0, "historical_launches"),
            _check_numeric_range(launches, "localization_readiness_score", 0.0, 1.0, "historical_launches"),
            _check_numeric_range(launches, "seasonality_index", 0.0, 1.0, "historical_launches"),
            _check_numeric_range(launches, "successful_launch", 0.0, 1.0, "historical_launches"),
            _check_non_negative(launches, "budget_usd", "historical_launches"),
            _check_non_negative(launches, "marketing_commitment_usd", "historical_launches"),
        ]
    )

    return results


def validate_metric_registry(registry_path: Path = DEFAULT_REGISTRY_PATH) -> list[QualityCheckResult]:
    results = [_check_file_exists(registry_path, "metric_registry")]
    if not results[0].passed:
        return results

    payload = json.loads(registry_path.read_text(encoding="utf-8"))
    metrics = payload.get("metrics", [])
    required_fields = {
        "metric_id",
        "display_name",
        "stakeholder_domain",
        "grain",
        "formula",
        "source_tables",
        "owner",
        "certified",
    }
    metric_ids = [metric.get("metric_id", "") for metric in metrics]
    duplicate_count = len(metric_ids) - len(set(metric_ids))

    results.append(_pass("metric_registry_not_empty", f"Found {len(metrics)} metrics") if metrics else _fail("metric_registry_not_empty", "No metrics found"))
    results.append(
        _pass("metric_registry_metric_id_unique", "Metric IDs are unique")
        if duplicate_count == 0
        else _fail("metric_registry_metric_id_unique", f"Found {duplicate_count} duplicate metric IDs")
    )

    invalid_metrics: list[str] = []
    for metric in metrics:
        missing = required_fields - set(metric.keys())
        has_valid_lists = isinstance(metric.get("grain"), list) and isinstance(metric.get("source_tables"), list)
        has_certification_flag = isinstance(metric.get("certified"), bool)
        if missing or not has_valid_lists or not has_certification_flag:
            invalid_metrics.append(str(metric.get("metric_id", "<missing metric_id>")))

    if invalid_metrics:
        results.append(_fail("metric_registry_schema_valid", f"Invalid metric definitions: {', '.join(invalid_metrics)}"))
    else:
        results.append(_pass("metric_registry_schema_valid", "All metric definitions match the contract"))

    return results


def validate_model_artifact(model_path: Path = DEFAULT_MODEL_PATH) -> list[QualityCheckResult]:
    results = [_check_file_exists(model_path, "launch_success_model")]
    if not results[0].passed:
        return results

    artifact = json.loads(model_path.read_text(encoding="utf-8"))
    required_fields = {"model_type", "model_version", "feature_columns", "coefficients", "scaler", "metrics"}
    missing = required_fields - set(artifact.keys())
    if missing:
        results.append(_fail("launch_success_model_schema_valid", f"Missing fields: {', '.join(sorted(missing))}"))
    else:
        results.append(_pass("launch_success_model_schema_valid", "Model artifact has required metadata"))

    metrics = artifact.get("metrics", {})
    roc_auc = metrics.get("roc_auc")
    if isinstance(roc_auc, (float, int)) and roc_auc >= 0.65:
        results.append(_pass("launch_success_model_auc_threshold", f"ROC-AUC {roc_auc} meets threshold"))
    else:
        results.append(_fail("launch_success_model_auc_threshold", f"ROC-AUC {roc_auc} is below threshold"))

    return results


def run_quality_checks(
    data_dir: Path = DEFAULT_DATA_DIR,
    registry_path: Path = DEFAULT_REGISTRY_PATH,
    model_path: Path = DEFAULT_MODEL_PATH,
) -> list[QualityCheckResult]:
    validators: list[Callable[[], list[QualityCheckResult]]] = [
        lambda: validate_generated_data(data_dir),
        lambda: validate_metric_registry(registry_path),
        lambda: validate_model_artifact(model_path),
    ]
    results: list[QualityCheckResult] = []
    for validator in validators:
        results.extend(validator())
    return results


def summarize_results(results: list[QualityCheckResult]) -> dict[str, int]:
    passed = sum(1 for result in results if result.passed)
    failed = len(results) - passed
    return {"total": len(results), "passed": passed, "failed": failed}


def format_results(results: list[QualityCheckResult]) -> str:
    lines = ["Data Quality Summary"]
    summary = summarize_results(results)
    lines.append(f"total={summary['total']} passed={summary['passed']} failed={summary['failed']}")
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        lines.append(f"[{status}] {result.check_name}: {result.details}")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--registry-path", default=str(DEFAULT_REGISTRY_PATH))
    parser.add_argument("--model-path", default=str(DEFAULT_MODEL_PATH))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    results = run_quality_checks(
        data_dir=Path(args.data_dir),
        registry_path=Path(args.registry_path),
        model_path=Path(args.model_path),
    )
    print(format_results(results))
    if any(not result.passed and result.severity == "error" for result in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
