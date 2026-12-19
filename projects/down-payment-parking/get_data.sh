#!/bin/sh
# Download monthly US market and T-bill returns from the Kenneth R. French Data
# Library, and this year's and last year's daily T-bill rates from the US Treasury.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/data/raw"
fetch() { curl -sSfL --retry 3 --max-time 60 -o "$1" "$2"; }

fetch ff.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
unzip -p ff.zip > ff_factors.csv
rm ff.zip
echo "Saved data/raw/ff_factors.csv"

rm -f tbill_rates_*.csv
this_year=$(date +%Y)
for year in $((this_year - 1)) "$this_year"; do
    url="https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/$year/all?type=daily_treasury_bill_rates&field_tdr_date_value=$year&page&_format=csv"
    if fetch rates.tmp "$url" && head -1 rates.tmp | grep -q '^Date,'; then
        mv rates.tmp "tbill_rates_$year.csv"
        echo "Saved data/raw/tbill_rates_$year.csv"
    elif [ "$year" = "$this_year" ]; then
        # Expected in the first days of January. At any other time the dbt test
        # sources_are_current fails, so old rates are never published.
        rm -f rates.tmp
        echo "No T-bill rates for $year yet"
    else
        echo "Couldn't download T-bill rates for $year" >&2
        exit 1
    fi
done
