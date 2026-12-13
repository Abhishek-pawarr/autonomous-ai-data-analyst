from pydantic import BaseModel
from app.ai.graph import ask_with_graph
from fastapi import FastAPI, Query
from sqlalchemy import text

from app.database.connection import engine
from app.services.analytics import (
    get_revenue_by_customer,
    get_revenue_by_region,
    get_revenue_by_product
)

app = FastAPI(
    title="InsightAI",
    description="Autonomous AI Data Analyst",
    version="1.0.0"
)

class AgentRequest(BaseModel):
    question: str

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

@app.get("/analytics/revenue-by-customer")
def revenue_by_customer():
    rows = get_revenue_by_customer()

    return {
        "analysis": "Revenue by customer",
        "results": rows
    }

    with engine.connect() as connection:
        result = connection.execute(query)

        rows = result.mappings().all()

    return {
        "analysis": "Revenue by customer",
        "results": [dict(row) for row in rows]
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
        result = connection.execute(query)
        row = result.mappings().one()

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
        result = connection.execute(query)
        rows = result.mappings().all()

    return {
        "results": [
            {
                "month": row["month"].strftime("%Y-%m"),
                "total_revenue": float(row["total_revenue"])
            }
            for row in rows
        ]
    }

@app.post("/agent/ask")
def ask_agent(request: AgentRequest):
    answer = ask_with_graph(request.question)

    return {
        "question": request.question,
        "answer": answer
    }