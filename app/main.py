
from pydantic import BaseModel
from fastapi import FastAPI, Query
from sqlalchemy import text

from app.ai.graph import ask_with_graph

# Original database
from app.database.connection import engine

from app.services.analytics import (
    get_revenue_by_customer,
    get_revenue_by_region,
    get_revenue_by_product
)

# Olist analytics
from app.database.olist_connection import olist_engine

from app.services.olist_analytics import (
    get_revenue_by_category,
    get_revenue_by_state,
    get_delivery_performance,
    get_delivery_performance_by_state,
    get_top_customers,
    get_customer_purchase_frequency,
    get_repeat_customer_count
)


# --------------------------------------------------
# 1. Application configuration
# --------------------------------------------------

app = FastAPI(
    title="InsightAI",
    description="AI-Powered Data Analyst using LangGraph and Olist E-Commerce Data",
    version="2.0.0"
)


class AgentRequest(BaseModel):
    question: str


# --------------------------------------------------
# 2. General endpoints
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to InsightAI",
        "status": "running",
        "project": "Autonomous AI Data Analyst"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# 3. Original sample database endpoints
# --------------------------------------------------

@app.get("/analytics/revenue-by-customer")
def revenue_by_customer():
    rows = get_revenue_by_customer()

    return {
        "analysis": "Revenue by customer",
        "results": rows
    }


@app.get("/analytics/monthly-revenue")
def monthly_revenue(month: int = Query(ge=1, le=12)):

    query = text("""
        SELECT SUM(amount) AS total_revenue
        FROM orders
        WHERE EXTRACT(MONTH FROM order_date) = :month
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"month": month}
        )

        total = result.scalar_one_or_none()

    return {
        "month": month,
        "total_revenue": float(total) if total is not None else 0
    }


@app.get("/analytics/revenue-by-region")
def revenue_by_region():
    rows = get_revenue_by_region()

    return {
        "analysis": "Revenue by region",
        "results": rows
    }


@app.get("/analytics/revenue-by-product")
def revenue_by_product():
    rows = get_revenue_by_product()

    return {
        "analysis": "Revenue by product",
        "results": rows
    }


@app.get("/analytics/summary")
def analytics_summary():

    query = text("""
        SELECT
            COALESCE(SUM(amount), 0) AS total_revenue,
            COUNT(*) AS total_orders,
            COUNT(DISTINCT customer_id) AS unique_customers,
            COALESCE(AVG(amount), 0) AS average_order_value
        FROM orders
    """)

    with engine.connect() as connection:
        row = connection.execute(query).mappings().one()

    return {
        "total_revenue": float(row["total_revenue"]),
        "total_orders": row["total_orders"],
        "total_customers": row["unique_customers"],
        "average_order_value": float(row["average_order_value"])
    }


@app.get("/analytics/monthly-trend")
def monthly_trend():

    query = text("""
        SELECT
            DATE_TRUNC('month', order_date) AS month,
            SUM(amount) AS total_revenue
        FROM orders
        GROUP BY DATE_TRUNC('month', order_date)
        ORDER BY month
    """)

    with engine.connect() as connection:
        rows = connection.execute(query).mappings().all()

    return {
        "results": [
            {
                "month": row["month"].strftime("%Y-%m"),
                "total_revenue": float(row["total_revenue"])
            }
            for row in rows
        ]
    }


# --------------------------------------------------
# 4. Olist database endpoints
# --------------------------------------------------

@app.get("/analytics/olist/summary")
def olist_summary():

    query = text("""
        SELECT
            COALESCE(SUM(items.total_revenue), 0) AS total_revenue,
            COALESCE(SUM(items.total_orders), 0) AS total_orders,
            COALESCE(SUM(items.total_customers), 0) AS total_customers
        FROM (
            SELECT
                SUM(order_items.price) AS total_revenue,
                COUNT(DISTINCT orders.order_id) AS total_orders,
                COUNT(DISTINCT customers.customer_unique_id)
                    AS total_customers
            FROM order_items

            JOIN orders
                ON order_items.order_id = orders.order_id

            JOIN customers
                ON orders.customer_id = customers.customer_id

            WHERE orders.order_status = 'delivered'
        ) AS items
    """)

    with olist_engine.connect() as connection:
        row = connection.execute(query).mappings().one()

    total_revenue = float(row["total_revenue"])
    total_orders = int(row["total_orders"])
    total_customers = int(row["total_customers"])

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    return {
        "currency": "BRL",
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "average_order_value": round(average_order_value, 2),
        "order_status_filter": "delivered"
    }


@app.get("/analytics/olist/revenue-by-category")
def olist_revenue_by_category():

    rows = get_revenue_by_category()

    return {
        "analysis": "Revenue by product category",
        "currency": "BRL",
        "results": rows
    }


@app.get("/analytics/olist/revenue-by-state")
def olist_revenue_by_state():

    rows = get_revenue_by_state()

    return {
        "analysis": "Revenue by Brazilian state",
        "currency": "BRL",
        "results": rows
    }


@app.get("/analytics/olist/delivery")
def olist_delivery():

    result = get_delivery_performance()

    return {
        "analysis": "Overall delivery performance",
        "results": result
    }


@app.get("/analytics/olist/delivery-by-state")
def olist_delivery_by_state():

    rows = get_delivery_performance_by_state()

    return {
        "analysis": "Delivery performance by state",
        "results": rows
    }


@app.get("/analytics/olist/top-customers")
def olist_top_customers(
    limit: int = Query(default=10, ge=1, le=100)
):

    rows = get_top_customers(limit=limit)

    return {
        "analysis": "Top customers by revenue",
        "currency": "BRL",
        "results": rows
    }


@app.get("/analytics/olist/purchase-frequency")
def olist_purchase_frequency():

    rows = get_customer_purchase_frequency()

    return {
        "analysis": "Customer purchase frequency",
        "results": rows
    }


@app.get("/analytics/olist/repeat-customers")
def olist_repeat_customers():

    result = get_repeat_customer_count()

    return {
        "analysis": "Repeat customer analysis",
        "results": result
    }


# --------------------------------------------------
# 5. AI agent endpoint
# --------------------------------------------------

@app.post("/agent/ask")
def ask_agent(request: AgentRequest):

    answer = ask_with_graph(request.question)

    return {
        "question": request.question,
        "answer": answer
    }
