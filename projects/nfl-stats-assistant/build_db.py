"""Build data/processed/nfl.duckdb. Run: uv run python build_db.py"""

import os
from pathlib import Path

import duckdb

os.chdir(Path(__file__).parent)
final, temp = Path("data/processed/nfl.duckdb"), Path("data/processed/build.duckdb")
temp.unlink(missing_ok=True)
with duckdb.connect(str(temp)) as con:
    con.execute(Path("sql/build_db.sql").read_text())
    for table in ("games", "team_games", "plays", "players"):
        rows = con.execute(f"select count(*) from {table}").fetchone()[0]
        print(f"{table:12}{rows:>9,} rows")
temp.replace(final)
