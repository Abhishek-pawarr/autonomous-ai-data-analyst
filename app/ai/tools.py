from app.services.analytics import (
    get_revenue_by_product,
    get_revenue_by_region,
    get_revenue_by_customer
)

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
# Original sample database tools
# --------------------------------------------------

def get_product_revenue():
    return get_revenue_by_product()


def get_region_revenue():
    return get_revenue_by_region()


def get_customer_revenue():
    return get_revenue_by_customer()

def get_repeat_customer_metrics():
    return get_repeat_customer_count()


# --------------------------------------------------
# Olist database tools
# --------------------------------------------------

def get_category_revenue():
    return get_revenue_by_category()


def get_state_revenue():
    return get_revenue_by_state()


def get_delivery_metrics():
    return get_delivery_performance()


def get_state_delivery_metrics():
    return get_delivery_performance_by_state()


def get_top_customer_metrics():
    return get_top_customers()


def get_purchase_frequency_metrics():
    return get_customer_purchase_frequency()


# --------------------------------------------------
# Tool selection
# --------------------------------------------------



def choose_tool(question: str) -> str:
    """
    Select an analytics tool using ordered keyword rules.

    This is deterministic rule-based routing, not autonomous
    LLM tool selection.
    """

    question = question.lower().strip()

    # Delivery analytics
    delivery_keywords = [
        "delivery",
        "deliveries",
        "delivered",
        "late delivery",
        "late deliveries",
        "shipping",
        "on-time",
        "on time"
    ]

    if any(word in question for word in delivery_keywords):
        if any(word in question for word in [
            "state", "states", "region", "location", "where"
        ]):
            return "delivery_state"

        return "delivery"

    # Repeat-customer analytics
    if any(phrase in question for phrase in [
        "repeat purchase",
        "repeat purchases",
        "repeat customer",
        "repeat customers",
        "returning customer",
        "returning customers",
        "purchased more than once",
        "purchase more than once",
        "bought more than once"
    ]):
        return "repeat_customers"

    # Customer purchase frequency distribution
    if any(phrase in question for phrase in [
        "purchase frequency",
        "order frequency",
        "orders per customer",
        "how many orders per customer",
        "customer frequency distribution"
    ]):
        return "purchase_frequency"

    # Top customers
    if any(phrase in question for phrase in [
        "top customer",
        "top customers",
        "top 10",
        "highest spending customer",
        "highest revenue customer",
        "best customer",
        "highest spending customers"
    ]):
        return "top_customers"

    # Product category analytics
    if any(word in question for word in [
        "category", "categories", "health", "beauty"
    ]):
        return "category"

    # Geographic revenue analytics
    if any(word in question for word in [
        "state", "states", "brazilian state"
    ]):
        return "state"

    # Original sample database tools
    if any(word in question for word in [
        "product", "products", "laptop", "mouse"
    ]):
        return "product"

    if any(word in question for word in [
        "region", "regions", "location"
    ]):
        return "region"

    if any(word in question for word in [
        "customer", "customers", "buyer"
    ]):
        return "customer"

    return "unknown"



# --------------------------------------------------
# Tool execution
# --------------------------------------------------

def execute_tool(tool_name: str):

    tools = {
        "product": get_product_revenue,
        "region": get_region_revenue,
        "customer": get_customer_revenue,
        "category": get_category_revenue,
        "state": get_state_revenue,
        "delivery": get_delivery_metrics,
        "delivery_state": get_state_delivery_metrics,
        "top_customers": get_top_customer_metrics,
        "purchase_frequency": get_purchase_frequency_metrics,
        "repeat_customers": get_repeat_customer_metrics
    }

    selected_function = tools.get(tool_name)

    if selected_function is None:
        return {"error": "Unknown tool"}

    return selected_function()

# --------------------------------------------------
# Top performer calculation
# --------------------------------------------------


def calculate_top_performer(data: list) -> dict:
    """
    Find the highest-revenue entry using Python.
    Only applies to analytics returning lists of revenue records.
    """

    if not isinstance(data, list) or not data:
        return {"error": "No business data available"}

    if "total_revenue" not in data[0]:
        return {}

    top_entry = max(
        data,
        key=lambda item: float(item["total_revenue"])
    )

    name = (
        top_entry.get("name")
        or top_entry.get("product")
        or top_entry.get("region")
        or top_entry.get("customer")
        or top_entry.get("category")
        or top_entry.get("state")
        or top_entry.get("customer_id")
    )

    return {
        "name": name,
        "total_revenue": float(top_entry["total_revenue"])
    }
