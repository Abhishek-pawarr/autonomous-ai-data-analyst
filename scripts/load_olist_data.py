
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

# --------------------------------------------------
# Configuration
# --------------------------------------------------

DATA_FOLDER = Path(r"D:\insight_ai_chatbot")

DATABASE_URL = os.getenv("OLIST_DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "Please set the OLIST_DATABASE_URL environment variable."
    )

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

from sqlalchemy import text

with engine.connect() as connection:
    current_database = connection.execute(
        text("SELECT current_database()")
    ).scalar_one()

if current_database != "insightai_olist":
    raise RuntimeError(
        f"Wrong database: {current_database}. "
        "Expected insightai_olist."
    )

print(f"Connected safely to: {current_database}")

# CSV filename -> PostgreSQL table name
FILES = {
    "olist_customers_dataset.csv": "customers",
    "olist_geolocation_dataset.csv": "geolocation",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "order_payments",
    "olist_order_reviews_dataset.csv": "order_reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}

# Columns that must remain strings (especially postal codes).
STRING_COLUMNS = {
    "customer_zip_code_prefix",
    "seller_zip_code_prefix",
    "geolocation_zip_code_prefix",
}

CHUNK_SIZE = 25_000


def load_csv_to_postgres(filename: str, table_name: str):
    file_path = DATA_FOLDER / filename

    print(f"\nLoading {filename} into {table_name}...")

    first_chunk = True
    total_rows = 0

    # Read the CSV in manageable chunks.
    for chunk in pd.read_csv(
        file_path,
        chunksize=CHUNK_SIZE,
        dtype={
            column: "string"
            for column in STRING_COLUMNS
        }
    ):
        # Load each chunk into PostgreSQL.
        chunk.to_sql(
            name=table_name,
            con=engine,
            if_exists="fail" if first_chunk else "append",
            index=False,
            method="multi",
            chunksize=1000
        )

        total_rows += len(chunk)
        first_chunk = False

        print(f"  Imported {total_rows:,} rows")

    print(f"Completed: {table_name} ({total_rows:,} rows)")


def main():
    for filename, table_name in FILES.items():
        load_csv_to_postgres(filename, table_name)

    print("\nAll CSV files imported successfully!")


if __name__ == "__main__":
    main()
