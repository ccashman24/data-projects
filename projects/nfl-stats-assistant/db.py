"""The one thing the assistant may do: run a read-only query on the NFL database."""

import threading
from pathlib import Path

import duckdb

DB = Path(__file__).parent / "data/processed/nfl.duckdb"
MAX_ROWS = 50
TIMEOUT_SECONDS = 20


class QueryError(Exception):
    """A problem the assistant can read and fix, such as a misspelled column."""


def run_query(sql):
    """Run one SELECT. Returns (column names, rows, whether rows were cut off)."""
    # read_only protects the data; the other settings block other files and the internet.
    con = duckdb.connect(str(DB), read_only=True,
                         config={"enable_external_access": "false", "lock_configuration": "true"})
    timer = threading.Timer(TIMEOUT_SECONDS, con.interrupt)
    try:
        statements = con.extract_statements(sql)
        if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
            raise QueryError("Send exactly one SELECT statement.")
        timer.start()
        result = con.execute(statements[0])
        columns = [c[0] for c in result.description]
        rows = result.fetchmany(MAX_ROWS + 1)
        return columns, rows[:MAX_ROWS], len(rows) > MAX_ROWS
    except duckdb.InterruptException:
        raise QueryError(f"Stopped after {TIMEOUT_SECONDS} seconds. Try a simpler query.") from None
    except duckdb.Error as e:
        raise QueryError(str(e)) from None
    finally:
        timer.cancel()
        con.close()
