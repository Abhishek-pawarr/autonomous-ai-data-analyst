from app.services.analytics import (
    get_revenue_by_product,
    get_revenue_by_region,
    get_revenue_by_customer
)


def get_product_revenue():
    return get_revenue_by_product()


def get_region_revenue():
    return get_revenue_by_region()


def get_customer_revenue():
    return get_revenue_by_customer()

def choose_tool(question: str) -> str:
    question = question.lower()

    if any(word in question for word in ["product", "products", "laptop", "mouse"]):
        return "product"

    elif any(word in question for word in ["region", "regions", "location"]):
        return "region"

    elif any(word in question for word in ["customer", "customers", "buyer"]):
        return "customer"

    else:
        return "unknown"


def execute_tool(tool_name: str):
    if tool_name == "product":
        return get_product_revenue()

    elif tool_name == "region":
        return get_region_revenue()

    elif tool_name == "customer":
        return get_customer_revenue()

    else:
        return {"error": "Unknown tool"}




def calculate_top_performer(data: list) -> dict:
    """
    Find the highest-revenue entry using Python.
    """

    if not data:
        return {"error": "No business data available"}

    top_entry = max(
        data,
        key=lambda item: float(item["total_revenue"])
    )

    name = (
        top_entry.get("name")
        or top_entry.get("product")
        or top_entry.get("region")
        or top_entry.get("customer")
    )

    return {
        "name": name,
        "total_revenue": float(top_entry["total_revenue"])
    }
