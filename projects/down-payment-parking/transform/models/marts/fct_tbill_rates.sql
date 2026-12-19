{{ config(post_hook="copy (from {{ this }}) to '../data/processed/fct_tbill_rates.parquet' (format parquet)") }}

-- One row per date and term for the year up to the newest rates.
select
    quote_date,
    term_weeks,
    term_weeks || ' weeks' as term,
    annual_rate,
    quote_date = max(quote_date) over (partition by term_weeks) as is_latest
from {{ ref('stg_treasury_bill_rates') }}
where quote_date > (select max(quote_date) - interval 1 year from {{ ref('stg_treasury_bill_rates') }})
