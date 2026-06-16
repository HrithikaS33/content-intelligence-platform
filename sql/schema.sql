-- Core dimensional model for content intelligence analytics.

create table if not exists dim_title (
    title_id varchar primary key,
    title_name varchar not null,
    content_type varchar not null,
    primary_genre varchar not null,
    maturity_rating varchar,
    original_language varchar,
    runtime_minutes integer,
    season_count integer,
    release_date date,
    launch_window varchar,
    is_original boolean not null,
    created_at timestamp default current_timestamp
);

create table if not exists dim_region (
    region_id varchar primary key,
    country_code varchar not null,
    region_name varchar not null,
    market_tier varchar not null,
    primary_language varchar,
    currency_code varchar not null
);

create table if not exists dim_date (
    date_id date primary key,
    calendar_year integer not null,
    calendar_month integer not null,
    calendar_week integer not null,
    day_of_week integer not null,
    is_weekend boolean not null
);

create table if not exists fact_viewing_session (
    session_id varchar primary key,
    title_id varchar not null references dim_title(title_id),
    region_id varchar not null references dim_region(region_id),
    member_id varchar not null,
    started_at timestamp not null,
    date_id date not null references dim_date(date_id),
    device_type varchar,
    profile_type varchar,
    minutes_viewed numeric(12, 2) not null,
    percent_completed numeric(5, 2) not null,
    is_completed boolean not null,
    is_rewatch boolean not null,
    source_system varchar not null
);

create table if not exists fact_title_cost (
    cost_id varchar primary key,
    title_id varchar not null references dim_title(title_id),
    cost_type varchar not null,
    cost_amount_usd numeric(18, 2) not null,
    amortization_start_date date,
    amortization_months integer,
    source_system varchar not null
);

create table if not exists fact_marketing_spend (
    spend_id varchar primary key,
    title_id varchar not null references dim_title(title_id),
    region_id varchar not null references dim_region(region_id),
    date_id date not null references dim_date(date_id),
    campaign_id varchar not null,
    channel varchar not null,
    spend_usd numeric(18, 2) not null,
    attributed_starts integer,
    source_system varchar not null
);

create table if not exists fact_subscriber_daily (
    subscriber_day_id varchar primary key,
    member_id varchar not null,
    title_id varchar references dim_title(title_id),
    region_id varchar not null references dim_region(region_id),
    date_id date not null references dim_date(date_id),
    subscription_revenue_usd numeric(12, 2) not null,
    is_new_subscriber boolean not null,
    is_retained_30d boolean,
    churn_risk_delta numeric(8, 4),
    source_system varchar not null
);

create table if not exists fact_launch_prediction_input (
    launch_input_id varchar primary key,
    title_id varchar not null references dim_title(title_id),
    region_id varchar not null references dim_region(region_id),
    planned_launch_date date not null,
    budget_usd numeric(18, 2),
    marketing_commitment_usd numeric(18, 2),
    genre_popularity_index numeric(8, 4),
    talent_popularity_index numeric(8, 4),
    similar_title_engagement_score numeric(8, 4),
    localization_readiness_score numeric(8, 4),
    seasonality_index numeric(8, 4),
    source_metadata_system varchar not null,
    ingested_at timestamp default current_timestamp
);

create table if not exists metric_definition (
    metric_id varchar primary key,
    metric_name varchar not null,
    stakeholder_domain varchar not null,
    grain varchar not null,
    formula varchar not null,
    owner varchar not null,
    certified boolean not null default false,
    updated_at timestamp default current_timestamp
);
