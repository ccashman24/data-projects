-- Also exported as Parquet, because Evidence ships an older DuckDB that can't open this database.
{{ config(post_hook="copy (from {{ this }}) to '../data/processed/fct_saving_windows.parquet' (format parquet)") }}

-- One row per strategy, starting month and time frame.
-- Final savings = starting amount * start_multiple + monthly savings * monthly_multiple.
-- Monthly savings go in at the end of each month, so the last one earns nothing.
with horizons as (
    select unnest([12, 24, 36, 48, 60]) as months
)
select
    a.strategy,
    a.month as start_month,
    b.month as end_month,
    h.months // 12 as years,
    b.growth / (a.growth / (1 + a.monthly_return)) as start_multiple,
    sum(b.growth / m.growth) as monthly_multiple
from {{ ref('int_strategy_growth') }} a
cross join horizons h
join {{ ref('int_strategy_growth') }} b
    on b.strategy = a.strategy and b.month_number = a.month_number + h.months - 1
join {{ ref('int_strategy_growth') }} m
    on m.strategy = a.strategy and m.month_number between a.month_number and b.month_number
group by a.strategy, a.month, b.month, h.months, a.growth, a.monthly_return, b.growth
