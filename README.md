# Data projects

Personal data analysis and data science projects.

| Project | Question | Tools | Status |
| --- | --- | --- | --- |
| [Down payment race](projects/down-payment-race/) | How long does it take to save a down payment in the DC suburbs? | DuckDB, pandas, matplotlib | Complete |

## Setup

Requires [uv](https://docs.astral.sh/uv/).

    uv sync

## Start a project

    cp -R projects/_template projects/my-project

Then fill in the question in its README and open `analysis.ipynb`.
Add packages with `uv add <package>`.
