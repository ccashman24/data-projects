-- Every strategy and time frame should have one row per possible starting month.
with n as (select count(*) as months from {{ ref('stg_market_returns') }})
select strategy, years, count(*) as windows, count(distinct start_month) as starts
from {{ ref('fct_saving_windows') }}, n
group by strategy, years, n.months
having count(*) <> n.months - years * 12 + 1 or count(distinct start_month) <> count(*)
