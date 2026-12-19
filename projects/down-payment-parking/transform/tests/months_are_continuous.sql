-- Fails if any month is missing, or if a missing-value code (-99.99) slipped in.
select month from (
    select month, stock_excess_return, tbill_return, lag(month) over (order by month) as previous
    from {{ ref('stg_market_returns') }}
)
where previous + interval 1 month <> month or stock_excess_return <= -0.99 or tbill_return <= -0.99
