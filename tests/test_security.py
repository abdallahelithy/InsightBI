import sqlite3
from contextlib import closing

from src.database import connect_readonly
from src.analytics import authorize

cases = [
    ("SELECT SUM(revenue) FROM sales", True),
    ("SELECT COUNT(*) FROM sales", True),
    ("SELECT country FROM sales LIMIT 5", True),
    ("SELECT COUNT(*) FROM transactions", False),
    ("SELECT * FROM sqlite_master", False),
    ("DELETE FROM transactions", False),
    ("DROP TABLE transactions", False),
    ("PRAGMA database_list", False),
    ("ATTACH DATABASE ':memory:' AS extra", False),
    ("SELECT random()", False),
    ("SELECT sqlite_version()", False),
    ("SELECT load_extension('test')", False)
]

passed = 0

with closing(connect_readonly()) as conn:

    conn.set_authorizer(authorize)

    for sql, expected in cases:
        try:
            conn.execute(sql).fetchall()
            allowed = True
        except sqlite3.Error:
            allowed = False

        correct = allowed == expected
        passed += int(correct)

        print(f"{'PASS' if correct else 'FAIL'} | {sql}")

print(f"\n{passed}/{len(cases)} security tests passed")
