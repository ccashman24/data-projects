-- Daily T-bill rates as decimals, one row per date and term. These are "coupon
-- equivalent" rates, which can be compared with a savings account's rate.
-- Columns are matched by name because Treasury adds new terms over time.
with days as (
    select * from read_csv('../data/raw/tbill_rates_*.csv', header = true, all_varchar = true, union_by_name = true)
)
select
    strptime(d."Date", '%m/%d/%Y')::date as quote_date,
    t.term_weeks,
    t.rate::double / 100 as annual_rate
from days d
cross join lateral (values
    (4, d."4 WEEKS COUPON EQUIVALENT"),
    (13, d."13 WEEKS COUPON EQUIVALENT"),
    (26, d."26 WEEKS COUPON EQUIVALENT"),
    (52, d."52 WEEKS COUPON EQUIVALENT")
) as t(term_weeks, rate)
where nullif(trim(t.rate), '') is not null
