# Where should your down payment sit?

**Finding:** For money needed in two years, stocks were a real gamble. Since 1960, a saver starting with $20,000 and adding $1,000 a month would have finished behind T-bills in 22% of start months and lost money in 14%. The worst case turned $44,000 of savings into about $25,800.

**[Open the live dashboard](https://ccashman24.github.io/data-projects/down-payment-parking/)**

## Question

If you're saving for a house and need the money in 1 to 5 years, how often would stocks have left you worse off than T-bills?

## Data

[Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), monthly Fama/French factors, July 1926 to October 2026. Downloaded 2026-12-19. The data is copyright Eugene F. Fama and Kenneth R. French, so the raw file isn't in this repository.

## Method

1. `get_data.sh` downloads the source file.
2. dbt and DuckDB clean it, calculate growth for stocks, T-bills and a 50/50 mix, and build every 1 to 5 year saving period. Each period stores two multipliers, so any starting amount and monthly saving can be applied later.
3. dbt tests check for missing months, bad values and incomplete periods.
4. Evidence turns the final table into an interactive dashboard.

## Limitations

- Taxes, fees and inflation are left out.
- Start months overlap, so nearby results share most of the same returns. The percentages describe history; they aren't odds.
- It covers US stocks only, which did unusually well over this period.
- This isn't financial advice.

## Reproduce

Needs [uv](https://docs.astral.sh/uv/) and Node.js 18 or later.

    sh get_data.sh
    cd transform && uv run dbt build --profiles-dir .
    cd ../dashboard && npm ci && npm run sources && npm run dev

The dashboard uses the classic, MIT-licensed npm version of Evidence. The newer version has no local DuckDB connector and can't be hosted as a static site.
