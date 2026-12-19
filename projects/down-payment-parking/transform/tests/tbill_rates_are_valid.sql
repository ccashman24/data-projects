-- Fails on duplicate days, implausible rates, or a term missing from the newest rates.
select term_weeks, quote_date, 'duplicate' as problem
from {{ ref('fct_tbill_rates') }} group by all having count(*) > 1
union all
select term_weeks, quote_date, 'implausible rate'
from {{ ref('fct_tbill_rates') }} where annual_rate not between -0.01 and 0.25
union all
select null, max(quote_date), 'missing term'
from {{ ref('fct_tbill_rates') }} where is_latest
having count(distinct term_weeks) <> 4 or min(quote_date) < max(quote_date) - 10
