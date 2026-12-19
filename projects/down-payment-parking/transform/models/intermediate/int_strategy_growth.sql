-- Value of $1 at the end of each month for each strategy, rebalanced monthly.
with strategies as (
    select * from (values ('Stocks', 1.0), ('Half and half', 0.5), ('T-bills', 0.0)) as t(strategy, stock_share)
),
returns as (
    select
        s.strategy,
        r.month,
        row_number() over (partition by s.strategy order by r.month) as month_number,
        r.tbill_return + s.stock_share * r.stock_excess_return as monthly_return
    from {{ ref('stg_market_returns') }} r
    cross join strategies s
)
select
    *,
    exp(sum(ln(1 + monthly_return)) over (partition by strategy order by month_number)) as growth
from returns
