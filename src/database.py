import sqlite3
import pandas as pd
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "retail.db"


def build_database():
    files = list(DATA_DIR.glob("*.xlsx"))

    if len(files) != 1:
        raise ValueError("Expected one Excel file in data/")

    print("Loading dataset...")
    df = pd.read_excel(
        files[0],
        dtype={
            "InvoiceNo": str,
            "StockCode": str,
            "CustomerID": str
        }
    )

    df.columns = [
        "invoice_no",
        "stock_code",
        "description",
        "quantity",
        "invoice_date",
        "unit_price",
        "customer_id",
        "country"
    ]

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"]
    ).dt.strftime("%Y-%m-%d %H:%M:%S")

    print(f"Loaded {len(df):,} transaction rows")

    with closing(sqlite3.connect(DB_PATH)) as conn:
        with conn:
            conn.execute("DROP VIEW IF EXISTS sales")

            df.to_sql(
                "transactions",
                conn,
                if_exists="replace",
                index=False
            )

            conn.execute("""
                CREATE VIEW sales AS
                SELECT *,
                    quantity * unit_price AS revenue
                FROM transactions
                WHERE quantity > 0
                AND unit_price > 0
                AND invoice_no NOT LIKE 'C%'
            """)

    print("Database created successfully!")


def connect_readonly():
    return sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )


if __name__ == "__main__":
    build_database()

    with closing(connect_readonly()) as conn:
        result = pd.read_sql_query("""
            SELECT
                COUNT(*) AS sales_rows,
                COUNT(DISTINCT invoice_no) AS orders,
                ROUND(SUM(revenue), 2) AS revenue
            FROM sales
        """, conn)

        print(result.to_string(index=False))
