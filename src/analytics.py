import time
import sqlite3
import pandas as pd
from contextlib import closing

from src.database import connect_readonly
from src.validator import validate_sql

MAX_ROWS = 1000
TIMEOUT = 5

ALLOWED_FUNCTIONS = {
    "sum", "count", "avg", "min", "max",
    "round", "strftime", "date", "datetime",
    "substr", "substring", "lower", "upper",
    "coalesce", "nullif", "abs", "length",
    "trim", "like", "glob", "total",
    "cast", "replace", "ifnull"
}


def authorize(action, arg1, arg2, db, source):

    if action == sqlite3.SQLITE_SELECT:
        return sqlite3.SQLITE_OK

    if action == sqlite3.SQLITE_READ:

        if db != "main":
            return sqlite3.SQLITE_DENY

        if arg1 == "sales":
            return sqlite3.SQLITE_OK

        if arg1 == "transactions" and source == "sales":
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_FUNCTION:
        if (arg2 or "").lower() in ALLOWED_FUNCTIONS:
            return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


def execute_query(sql):
    safe_sql = validate_sql(sql)

    with closing(connect_readonly()) as conn:

        conn.set_authorizer(authorize)

        deadline = time.monotonic() + TIMEOUT

        conn.set_progress_handler(
            lambda: int(time.monotonic() > deadline),
            1000
        )

        query = f"""
            SELECT * FROM ({safe_sql})
            LIMIT {MAX_ROWS + 1}
        """

        df = pd.read_sql_query(query, conn)

        if len(df) > MAX_ROWS:
            raise ValueError(
                "Too many results. Ask a more specific question."
            )

        return df
