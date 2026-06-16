from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ContentMetricInput:
    title_id: str
    hours_viewed: float
    unique_members: int
    completion_rate: float
    rewatch_rate: float
    content_cost_usd: float
    marketing_spend_usd: float
    attributed_subscription_revenue_usd: float
    max_hours_viewed: float
    max_unique_members: int


@dataclass(frozen=True)
class ContentMetricScore:
    title_id: str
    engagement_score: float
    content_roi: float
    revenue_to_cost_ratio: float
    cost_per_engaged_hour: float
    performance_tier: str


def _bounded(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(value, upper))


def _safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    if denominator == 0:
        return default
    return numerator / denominator


def engagement_score(
    *,
    hours_viewed: float,
    unique_members: int,
    completion_rate: float,
    rewatch_rate: float,
    max_hours_viewed: float,
    max_unique_members: int,
) -> float:
    """Compute a normalized engagement score on a 0-100 scale."""
    normalized_hours = _bounded(_safe_divide(hours_viewed, max_hours_viewed))
    normalized_members = _bounded(_safe_divide(unique_members, max_unique_members))
    bounded_completion = _bounded(completion_rate)
    bounded_rewatch = _bounded(rewatch_rate)

    score = (
        0.35 * normalized_hours
        + 0.30 * bounded_completion
        + 0.20 * bounded_rewatch
        + 0.15 * normalized_members
    )
    return round(score * 100, 2)


def content_roi(
    *,
    content_cost_usd: float,
    marketing_spend_usd: float,
    attributed_subscription_revenue_usd: float,
) -> float:
    total_investment = content_cost_usd + marketing_spend_usd
    value = _safe_divide(
        attributed_subscription_revenue_usd - total_investment,
        total_investment,
    )
    return round(value, 4)


def revenue_to_cost_ratio(
    *,
    content_cost_usd: float,
    marketing_spend_usd: float,
    attributed_subscription_revenue_usd: float,
) -> float:
    total_investment = content_cost_usd + marketing_spend_usd
    return round(_safe_divide(attributed_subscription_revenue_usd, total_investment), 4)


def cost_per_engaged_hour(
    *,
    content_cost_usd: float,
    marketing_spend_usd: float,
    hours_viewed: float,
) -> float:
    total_investment = content_cost_usd + marketing_spend_usd
    return round(_safe_divide(total_investment, hours_viewed), 2)


def performance_tier(
    *,
    engagement_score_value: float,
    roi_value: float,
    completion_rate: float,
    cost_per_hour: float,
) -> str:
    if engagement_score_value >= 75 and roi_value >= 0.5 and completion_rate >= 0.7:
        return "breakout"
    if engagement_score_value >= 60 and roi_value >= 0 and completion_rate >= 0.55:
        return "healthy"
    if roi_value < 0 and cost_per_hour > 10:
        return "needs_review"
    return "watchlist"


def score_content(metric_input: ContentMetricInput) -> ContentMetricScore:
    engagement = engagement_score(
        hours_viewed=metric_input.hours_viewed,
        unique_members=metric_input.unique_members,
        completion_rate=metric_input.completion_rate,
        rewatch_rate=metric_input.rewatch_rate,
        max_hours_viewed=metric_input.max_hours_viewed,
        max_unique_members=metric_input.max_unique_members,
    )
    roi = content_roi(
        content_cost_usd=metric_input.content_cost_usd,
        marketing_spend_usd=metric_input.marketing_spend_usd,
        attributed_subscription_revenue_usd=metric_input.attributed_subscription_revenue_usd,
    )
    ratio = revenue_to_cost_ratio(
        content_cost_usd=metric_input.content_cost_usd,
        marketing_spend_usd=metric_input.marketing_spend_usd,
        attributed_subscription_revenue_usd=metric_input.attributed_subscription_revenue_usd,
    )
    cost_per_hour = cost_per_engaged_hour(
        content_cost_usd=metric_input.content_cost_usd,
        marketing_spend_usd=metric_input.marketing_spend_usd,
        hours_viewed=metric_input.hours_viewed,
    )

    return ContentMetricScore(
        title_id=metric_input.title_id,
        engagement_score=engagement,
        content_roi=roi,
        revenue_to_cost_ratio=ratio,
        cost_per_engaged_hour=cost_per_hour,
        performance_tier=performance_tier(
            engagement_score_value=engagement,
            roi_value=roi,
            completion_rate=metric_input.completion_rate,
            cost_per_hour=cost_per_hour,
        ),
    )
