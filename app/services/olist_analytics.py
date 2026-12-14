
from sqlalchemy import text

from app.database.olist_connection import olist_engine


def get_revenue_by_category():
    
    """
    Calculate product revenue by English product category.

    Includes delivered orders only.
    Revenue is calculated from order item prices,
    excluding freight charges.
    """

    query = text("""
        SELECT
            CASE
                WHEN products.product_category_name = 'pc_gamer'
                    THEN 'Gaming PCs'
                WHEN products.product_category_name =
                     'portateis_cozinha_e_preparadores_de_alimentos'
                    THEN 'Portable Kitchen Appliances'
                ELSE COALESCE(
                    translation.product_category_name_english,
                    products.product_category_name,
                    'unknown'
                )
            END AS category,

            COUNT(DISTINCT orders.order_id) AS total_orders,
            COUNT(*) AS total_items,
            SUM(order_items.price) AS total_revenue

        FROM order_items

        JOIN orders
            ON order_items.order_id = orders.order_id

        JOIN products
            ON order_items.product_id = products.product_id

        LEFT JOIN category_translation AS translation
            ON products.product_category_name =
               translation.product_category_name

      WHERE orders.order_status = 'delivered'

        GROUP BY category
        ORDER BY total_revenue DESC
    """)

    with olist_engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [
        {
            "category": row["category"],
            "total_orders": row["total_orders"],
            "total_items": row["total_items"],
            "total_revenue": float(row["total_revenue"] or 0)
        }
        for row in results
    ]


def get_revenue_by_state():
    """
    Calculate product revenue by customer state.

    Includes delivered orders only.
    Revenue excludes freight charges.
    """


    query = text("""
        SELECT
            customers.customer_state AS state,
            COUNT(DISTINCT orders.order_id) AS total_orders,
            COUNT(*) AS total_items,
            SUM(order_items.price) AS total_revenue

        FROM order_items

        JOIN orders
            ON order_items.order_id = orders.order_id

        JOIN customers
            ON orders.customer_id = customers.customer_id

        WHERE orders.order_status = 'delivered'
        
        GROUP BY customers.customer_state
        ORDER BY total_revenue DESC
    """)

    with olist_engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [
        {
            "state": row["state"],
            "total_orders": row["total_orders"],
            "total_items": row["total_items"],
            "total_revenue": float(row["total_revenue"] or 0)
        }
        for row in results
    ]

def get_delivery_performance():
    """
    Calculate delivery performance for completed orders.

    Only includes delivered orders with valid purchase,
    delivery, and estimated delivery timestamps.

    An order is late if its delivery calendar date
    is after its estimated delivery calendar date.
    """

    query = text("""
        SELECT
            COUNT(*) AS total_delivered_orders,

            ROUND(
                AVG(
                    EXTRACT(
                        EPOCH FROM (
                            order_delivered_customer_date::timestamp
                            - order_purchase_timestamp::timestamp
                        )
                    ) / 86400
                )::numeric,
                2
            ) AS avg_delivery_days,

            COUNT(*) FILTER (
                WHERE order_delivered_customer_date::date
                    > order_estimated_delivery_date::date
                
            ) AS late_orders,

            COUNT(*) FILTER (
                WHERE order_delivered_customer_date::date
                    <= order_estimated_delivery_date::date
            ) AS on_time_orders

        FROM orders

        WHERE order_status = 'delivered'
          AND order_purchase_timestamp IS NOT NULL
          AND order_delivered_customer_date IS NOT NULL
          AND order_estimated_delivery_date IS NOT NULL
    """)

    with olist_engine.connect() as connection:
        row = connection.execute(query).mappings().one()

    total = row["total_delivered_orders"]
    late = row["late_orders"]

    return {
        "total_delivered_orders": total,
        "avg_delivery_days": float(row["avg_delivery_days"] or 0),
        "late_orders": late,
        "on_time_orders": row["on_time_orders"],
        "late_delivery_percentage": round(
            late / total * 100, 2
        ) if total else 0
    }



def get_delivery_performance_by_state():
    """
    Calculate delivery performance by customer state.

    Only includes delivered orders with valid purchase,
    delivery, and estimated delivery timestamps.

    An order is late if its delivery calendar date
    is after its estimated delivery calendar date.
    """

    query = text("""
        SELECT
            customers.customer_state AS state,

            COUNT(*) AS delivered_orders,

            COUNT(*) FILTER (
                WHERE orders.order_delivered_customer_date::date
                    > orders.order_estimated_delivery_date::date
            ) AS late_orders,

            COUNT(*) FILTER (
                WHERE orders.order_delivered_customer_date::date
                    <= orders.order_estimated_delivery_date::date
            ) AS on_time_orders

        FROM orders

        JOIN customers
            ON orders.customer_id = customers.customer_id

        WHERE orders.order_status = 'delivered'
          AND orders.order_purchase_timestamp IS NOT NULL
          AND orders.order_delivered_customer_date IS NOT NULL
          AND orders.order_estimated_delivery_date IS NOT NULL

        GROUP BY customers.customer_state

        ORDER BY
            (
                COUNT(*) FILTER (
                    WHERE orders.order_delivered_customer_date::date
                        > orders.order_estimated_delivery_date::date
                )::numeric / NULLIF(COUNT(*), 0)
            ) DESC
    """)

    with olist_engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [
        {
            "state": row["state"],
            "delivered_orders": row["delivered_orders"],
            "late_orders": row["late_orders"],
            "on_time_orders": row["on_time_orders"],
            "late_delivery_percentage": round(
                row["late_orders"] / row["delivered_orders"] * 100,
                2
            ) if row["delivered_orders"] else 0
        }
        for row in results
    ]


def get_top_customers(limit=10):
    """
    Return top customers ranked by total product revenue.

    Uses customer_unique_id to identify actual customers.
    Includes delivered orders only.
    Revenue excludes freight charges.
    """
    query = text("""
        SELECT
            customers.customer_unique_id AS customer_id,

            COUNT(DISTINCT orders.order_id) AS total_orders,

            SUM(order_items.price) AS total_revenue,

            SUM(order_items.price)
                / NULLIF(COUNT(DISTINCT orders.order_id), 0)
                AS average_order_value

        FROM order_items

        JOIN orders
            ON order_items.order_id = orders.order_id

        JOIN customers
            ON orders.customer_id = customers.customer_id

        WHERE orders.order_status = 'delivered'

        GROUP BY customers.customer_unique_id

        ORDER BY total_revenue DESC

        LIMIT :limit
    """)

    with olist_engine.connect() as connection:
        results = connection.execute(
            query,
            {"limit": limit}
        ).mappings().all()

    return [
        {
            "customer_id": row["customer_id"],
            "total_orders": row["total_orders"],
            "total_revenue": float(row["total_revenue"] or 0),
            "average_order_value": float(
                row["average_order_value"] or 0
            )
        }
        for row in results
    ]


def get_customer_purchase_frequency():
    """
    Group unique customers by their number of delivered orders.
    """

    query = text("""
        SELECT
            order_count,
            COUNT(*) AS number_of_customers

        FROM (
            SELECT
                customers.customer_unique_id,
                COUNT(DISTINCT orders.order_id) AS order_count

            FROM customers

            JOIN orders
                ON customers.customer_id = orders.customer_id

            WHERE orders.order_status = 'delivered'

            GROUP BY customers.customer_unique_id
        ) AS customer_orders

        GROUP BY order_count
        ORDER BY order_count
    """)

    with olist_engine.connect() as connection:
        results = connection.execute(query).mappings().all()

    return [
        {
            "order_count": row["order_count"],
            "number_of_customers": row["number_of_customers"]
        }
        for row in results
    ]


def get_repeat_customer_count():
    """
    Return the number of unique customers with more than
    one delivered order.
    """
    frequency_data = get_customer_purchase_frequency()

    repeat_customers = sum(
        row["number_of_customers"]
        for row in frequency_data
        if row["order_count"] > 1
    )

    total_customers = sum(
        row["number_of_customers"]
        for row in frequency_data
    )

    return {
        "total_customers": total_customers,
        "repeat_customers": repeat_customers,
        "one_time_customers": total_customers - repeat_customers
    }
