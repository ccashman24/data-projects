#!/bin/sh
# Download monthly US market and T-bill returns from the Kenneth R. French Data Library.
set -e
here=$(cd "$(dirname "$0")" && pwd)
cd "$here/data/raw"
curl -sSfL --retry 2 --max-time 60 -o ff.zip \
    https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
unzip -p ff.zip > ff_factors.csv
rm ff.zip
echo "Saved data/raw/ff_factors.csv"
