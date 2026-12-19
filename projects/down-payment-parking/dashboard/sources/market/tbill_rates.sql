select quote_date, term_weeks, term, annual_rate, is_latest
from read_parquet('../data/processed/fct_tbill_rates.parquet')
