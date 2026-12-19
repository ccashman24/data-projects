# The down payment race

**Finding:** For a saver starting from $0 in the DC suburbs, the home you choose matters more than how fast prices rise. Switching from a lower-priced single-family home in Loudoun County, VA to the same tier in Frederick County, MD cuts the wait from 4.5 to 2.8 years. Flat prices, instead of 3% annual growth, cut it by only 0.5 years.

![Years to save, by county and home type](figures/years_to_save.png)

## Question

How long does it take to save a down payment in six DC-area counties, and what matters most: the home, the county or price growth?

## Data

Downloaded 2026-12-19 into `data/raw/` (not in git). Check each publisher's terms before reusing the data.

| File | Source |
| --- | --- |
| `zhvi_county_sfr.csv`, `zhvi_county_sfr_low.csv` | [Zillow Research](https://www.zillow.com/research/data/): ZHVI by county for single-family homes, monthly, smoothed and seasonally adjusted (middle and lower price tiers) |
| `zhvi_county_3br.csv` | Zillow Research: ZHVI by county, 3-bedroom homes |
| `mortgage_pmms.csv` | [Freddie Mac PMMS](https://www.freddiemac.com/pmms): weekly 30-year fixed rate |
| `saipe_2024.txt` | [Census SAIPE](https://www.census.gov/programs-surveys/saipe.html): 2024 median household income by county (not used yet) |

## Method

`sql/prices_long.sql` reshapes the Zillow files with DuckDB. `model.py` steps savings and home prices forward one month at a time until savings cover 10% down plus 3% closing costs. The example saver puts away $1,500 a month at 4% interest, and prices rise 3% a year. The notebook then changes one assumption at a time. It also finds the monthly rent at which renting and buying cost the same.

![What changes the timeline](figures/levers.png)

![Income needed by county](figures/income_needed.png)

## Limitations

- 3-bedroom homes stand in for townhomes, because Zillow has no county townhome series. They also include detached homes and some 3-bedroom condos.
- ZHVI estimates typical values; it doesn't show what is for sale.
- "Lower-priced" means the lower tier within each county, so homes aren't alike across counties.
- Taxes, insurance and PMI are flat estimates, and HOA fees are left out.
- Growth and interest rates are scenarios, not forecasts.

## Reproduce

Download the files above into `data/raw/`, then run `analysis.ipynb` top to bottom.

`my_plan.py` runs the same model on personal numbers kept in `my_numbers.local.toml`, which git ignores.
