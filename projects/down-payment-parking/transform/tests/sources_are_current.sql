-- Fails if a source has stopped updating, so old data is never published as new.
-- Treasury posts every business day. The French library runs up to about three months behind.
select 'Treasury rates' as source, max(quote_date) as newest
from {{ ref('stg_treasury_bill_rates') }}
having max(quote_date) < current_date - 10
union all
select 'French library', max(month)
from {{ ref('stg_market_returns') }}
having max(month) < current_date - 150
