select strategy, start_month, end_month, years, start_multiple, monthly_multiple
from read_parquet('../data/processed/fct_saving_windows.parquet')
