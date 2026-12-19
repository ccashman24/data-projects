-- Latest home values for counties within a wider DC search area.
select
    replace(b.RegionName, ' County', '') || ', ' || b.State as county,
    b."2026-11-30" as price,
    b."2026-11-30" / b."2025-11-30" - 1 as change_1yr,
    s."2026-11-30" as lower_single_family
from read_csv('data/raw/zhvi_county_3br.csv') b
join read_csv('data/raw/zhvi_county_sfr_low.csv') s using (RegionID)
where (cast(b.StateCodeFIPS as int), cast(b.MunicipalCodeFIPS as int)) in
    ((51, 107), (51, 59), (51, 153), (51, 61), (51, 43), (51, 69), (51, 840), (51, 187),
     (51, 179), (51, 177), (51, 47), (51, 683), (24, 21), (24, 43), (24, 31), (54, 37), (54, 3))
order by price
