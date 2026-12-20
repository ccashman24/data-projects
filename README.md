# Data projects

Personal data analysis and data science projects.

| Project | Question | Tools | Status |
| --- | --- | --- | --- |
| [Down payment race](projects/down-payment-race/) | How long does it take to save a down payment in the DC suburbs? | DuckDB, pandas, matplotlib | Complete |
| [NFL safe leads](projects/nfl-safe-lead/) | When is an NFL lead 95% safe? | DuckDB, pandas, scikit-learn, matplotlib | Complete |
| [Where should your down payment sit?](projects/down-payment-parking/) ([dashboard](https://ccashman24.github.io/data-projects/down-payment-parking/)) | How often would stocks have beaten T-bills for money needed in 1 to 5 years? | dbt, DuckDB, Evidence | Complete |
| [NFL stats assistant](projects/nfl-stats-assistant/) | Can an AI model answer NFL questions correctly by writing its own SQL? | Claude API, DuckDB, Python | In progress |

## Setup

Requires [uv](https://docs.astral.sh/uv/).

    uv sync

## Start a project

    cp -R projects/_template projects/my-project

Then fill in the question in its README and open `analysis.ipynb`.
Add packages with `uv add <package>`.
