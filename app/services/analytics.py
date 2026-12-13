from sqlalchemy import text
from app.database.connection import engine


def get_revenue_by_customer():

    query = text("""
        SELECT
            customers.name,
            SUM(orders.amount) AS total_revenue
        FROM customers
        JOIN orders
            ON customers.customer_id = orders.customer_id
        GROUP BY customers.name
        ORDER BY total_revenue DESC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)
        rows = result.mappings().all()

    return [dict(row) for row in rows]

def get_revenue_by_region():

    query = text("""
        SELECT
            customers.region,
            SUM(orders.amount) AS total_revenue
        FROM customers
        JOIN orders
            ON customers.customer_id = orders.customer_id
        GROUP BY customers.region
        ORDER BY total_revenue DESC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)
        rows = result.mappings().all()

    return [
        {
            "region": row["region"],
            "total_revenue": float(row["total_revenue"])
        }
        for row in rows
    ]

def get_revenue_by_product():

    query = text("""
        SELECT
            product,
            SUM(amount) AS total_revenue
        FROM orders
        GROUP BY product
        ORDER BY total_revenue DESC
    """)

    with engine.connect() as connection:
        result = connection.execute(query)
        rows = result.mappings().all()

    return [
        {
            "product": row["product"],
            "total_revenue": float(row["total_revenue"])
        }
        for row in rows
    ]