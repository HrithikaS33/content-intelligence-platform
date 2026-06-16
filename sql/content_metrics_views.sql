-- Business-facing marts for engagement, ROI, and launch-readiness analytics.

create or replace view mart_title_engagement_daily as
select
    v.date_id,
    v.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    v.region_id,
    r.market_tier,
    count(*) as starts,
    count(distinct v.member_id) as unique_members,
    sum(v.minutes_viewed) / 60.0 as hours_viewed,
    avg(v.percent_completed) as avg_percent_completed,
    sum(case when v.is_completed then 1 else 0 end) * 1.0 / nullif(count(*), 0) as completion_rate,
    sum(case when v.is_rewatch then 1 else 0 end) * 1.0 / nullif(count(*), 0) as rewatch_rate
from fact_viewing_session v
join dim_title t on v.title_id = t.title_id
join dim_region r on v.region_id = r.region_id
group by
    v.date_id,
    v.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    v.region_id,
    r.market_tier;

create or replace view mart_title_roi_summary as
with engagement as (
    select
        title_id,
        sum(starts) as starts,
        sum(unique_members) as unique_member_days,
        sum(hours_viewed) as hours_viewed,
        avg(completion_rate) as completion_rate,
        avg(rewatch_rate) as rewatch_rate
    from mart_title_engagement_daily
    group by title_id
),
costs as (
    select
        title_id,
        sum(cost_amount_usd) as content_cost_usd
    from fact_title_cost
    group by title_id
),
marketing as (
    select
        title_id,
        sum(spend_usd) as marketing_spend_usd
    from fact_marketing_spend
    group by title_id
),
subscriber_value as (
    select
        title_id,
        sum(subscription_revenue_usd) as attributed_subscription_revenue_usd,
        sum(case when is_new_subscriber then subscription_revenue_usd else 0 end) as acquisition_revenue_usd,
        sum(case when is_retained_30d then subscription_revenue_usd else 0 end) as retained_revenue_usd
    from fact_subscriber_daily
    where title_id is not null
    group by title_id
)
select
    t.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    coalesce(e.starts, 0) as starts,
    coalesce(e.hours_viewed, 0) as hours_viewed,
    coalesce(e.completion_rate, 0) as completion_rate,
    coalesce(e.rewatch_rate, 0) as rewatch_rate,
    coalesce(c.content_cost_usd, 0) as content_cost_usd,
    coalesce(m.marketing_spend_usd, 0) as marketing_spend_usd,
    coalesce(s.attributed_subscription_revenue_usd, 0) as attributed_subscription_revenue_usd,
    coalesce(s.acquisition_revenue_usd, 0) as acquisition_revenue_usd,
    coalesce(s.retained_revenue_usd, 0) as retained_revenue_usd,
    coalesce(c.content_cost_usd, 0) + coalesce(m.marketing_spend_usd, 0) as total_investment_usd,
    coalesce(s.attributed_subscription_revenue_usd, 0)
        / nullif(coalesce(c.content_cost_usd, 0) + coalesce(m.marketing_spend_usd, 0), 0) as revenue_to_cost_ratio,
    (
        coalesce(s.attributed_subscription_revenue_usd, 0)
        - coalesce(c.content_cost_usd, 0)
        - coalesce(m.marketing_spend_usd, 0)
    ) / nullif(coalesce(c.content_cost_usd, 0) + coalesce(m.marketing_spend_usd, 0), 0) as content_roi,
    (coalesce(c.content_cost_usd, 0) + coalesce(m.marketing_spend_usd, 0))
        / nullif(coalesce(e.hours_viewed, 0), 0) as cost_per_engaged_hour
from dim_title t
left join engagement e on t.title_id = e.title_id
left join costs c on t.title_id = c.title_id
left join marketing m on t.title_id = m.title_id
left join subscriber_value s on t.title_id = s.title_id;

create or replace view mart_launch_success_features as
select
    l.launch_input_id,
    l.title_id,
    t.title_name,
    t.content_type,
    t.primary_genre,
    t.original_language,
    l.region_id,
    r.market_tier,
    l.planned_launch_date,
    l.budget_usd,
    l.marketing_commitment_usd,
    l.genre_popularity_index,
    l.talent_popularity_index,
    l.similar_title_engagement_score,
    l.localization_readiness_score,
    l.seasonality_index,
    coalesce(l.marketing_commitment_usd, 0) / nullif(coalesce(l.budget_usd, 0), 0) as marketing_to_budget_ratio
from fact_launch_prediction_input l
join dim_title t on l.title_id = t.title_id
join dim_region r on l.region_id = r.region_id;

create or replace view stakeholder_content_scorecard as
select
    title_id,
    title_name,
    content_type,
    primary_genre,
    starts,
    hours_viewed,
    completion_rate,
    rewatch_rate,
    content_roi,
    revenue_to_cost_ratio,
    cost_per_engaged_hour,
    case
        when content_roi >= 0.50 and completion_rate >= 0.70 then 'breakout'
        when content_roi >= 0.00 and completion_rate >= 0.55 then 'healthy'
        when content_roi < 0.00 and cost_per_engaged_hour > 10 then 'needs_review'
        else 'watchlist'
    end as performance_tier
from mart_title_roi_summary;
