-- Monthly returns as decimals. The source file also holds notes and an annual
-- table, so read it as plain lines and keep only those that start with a
-- six-digit year and month.
with lines as (
    select unnest(string_split(content, chr(10))) as line
    from read_text('../data/raw/ff_factors.csv')
),
fields as (
    select list_transform(string_split(line, ','), lambda x: trim(x, ' ' || chr(13))) as f
    from lines
)
select
    -- try_ because DuckDB may convert the annual rows before filtering them out;
    -- the not_null test on month catches any real failure.
    try_strptime(f[1] || '01', '%Y%m%d')::date as month,
    try_cast(f[2] as double) / 100 as stock_excess_return,
    try_cast(f[5] as double) / 100 as tbill_return
from fields
where regexp_full_match(f[1], '\d{6}')
