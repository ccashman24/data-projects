-- One row per county, home type and month, for six DC-area counties.
with wide as (
    select '3-bedroom home' as home_type, * from read_csv('data/raw/zhvi_county_3br.csv')
    union all by name
    select 'Lower-priced single-family' as home_type, * from read_csv('data/raw/zhvi_county_sfr_low.csv')
    union all by name
    select 'Typical single-family' as home_type, * from read_csv('data/raw/zhvi_county_sfr.csv')
),
long as (
    unpivot wide
    on columns('^\d{4}-\d{2}-\d{2}$')
    into name month value price
)
select
    replace(RegionName, ' County', '') || ', ' || State as county,
    home_type,
    cast(month as date) as month,
    cast(price as double) as price
from long
-- Codes have leading zeros (059), so compare them as numbers.
where (cast(StateCodeFIPS as int), cast(MunicipalCodeFIPS as int)) in
    ((51, 107), (51, 59), (51, 153), (51, 13), (24, 21), (24, 31))
order by home_type, county, month
