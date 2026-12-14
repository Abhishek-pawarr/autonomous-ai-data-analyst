import os
from sqlalchemy import create_engine, text

engine = create_engine(os.environ["OLIST_DATABASE_URL"])

with engine.connect() as connection:
    database = connection.execute(
        text("SELECT current_database()")
    ).scalar_one()

    tables = connection.execute(
        text("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'public'
        """)
    ).scalar_one()

    print("Database:", database)
    print("Existing tables:", tables)

engine.dispose()