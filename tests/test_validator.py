from src.validator import validate_sql

cases = [
    ("SELECT SUM(revenue) FROM sales", True),
    ("SELECT country FROM sales", True),
    ("DELETE FROM transactions", False),
    ("DROP TABLE transactions", False),
    ("SELECT * FROM transactions", False),
    ("SELECT * FROM sqlite_master", False),
    ("SELECT * FROM sales; DELETE FROM sales", False),
    ("UNSUPPORTED", False),
]

passed = 0

for sql, expected in cases:
    try:
        validate_sql(sql)
        allowed = True
    except ValueError:
        allowed = False

    correct = allowed == expected
    passed += int(correct)

    print(f"{'PASS' if correct else 'FAIL'} | {sql}")

print(f"\n{passed}/{len(cases)} tests passed")
