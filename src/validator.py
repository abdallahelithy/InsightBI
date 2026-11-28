import sqlglot
from sqlglot import exp


def validate_sql(sql):
    if not sql or sql.strip().upper() == "UNSUPPORTED":
        raise ValueError("Question cannot be answered.")

    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except sqlglot.errors.ParseError:
        raise ValueError("Invalid SQL syntax.")

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    query = statements[0]

    if not isinstance(query, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    tables = list(query.find_all(exp.Table))

    if not tables or any(
        table.name.lower() != "sales"
        or table.db or table.catalog
        for table in tables
    ):
        raise ValueError("Only the sales view is allowed.")

    if query.find(exp.CTE):
        raise ValueError("CTEs are not supported yet.")

    return query.sql(dialect="sqlite")
