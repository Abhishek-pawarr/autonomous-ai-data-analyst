
from app.services.olist_analytics import (
    get_revenue_by_category,
    get_revenue_by_state,
    get_delivery_performance,
    get_delivery_performance_by_state,
    get_top_customers,
    get_customer_purchase_frequency,
    get_repeat_customer_count,
)


def test_category_revenue_matches_total_revenue():
    categories = get_revenue_by_category()

    assert len(categories) == 74

    total_revenue = sum(
        item["total_revenue"] for item in categories
    )

    assert round(total_revenue, 2) == 13221498.11


def test_state_revenue_matches_total_revenue():
    states = get_revenue_by_state()

    assert len(states) == 27

    total_revenue = sum(
        item["total_revenue"] for item in states
    )

    assert round(total_revenue, 2) == 13221498.11


def test_delivery_performance_totals():
    result = get_delivery_performance()

    assert result["total_delivered_orders"] == 96470
    assert result["late_orders"] == 6534
    assert result["on_time_orders"] == 89936
    assert result["late_delivery_percentage"] == 6.77


def test_delivery_performance_by_state_matches_overall():
    overall = get_delivery_performance()
    states = get_delivery_performance_by_state()

    assert len(states) == 27

    assert sum(
        item["delivered_orders"] for item in states
    ) == overall["total_delivered_orders"]

    assert sum(
        item["late_orders"] for item in states
    ) == overall["late_orders"]

    assert sum(
        item["on_time_orders"] for item in states
    ) == overall["on_time_orders"]


def test_top_customers_are_ranked_by_revenue():
    customers = get_top_customers(10)

    assert len(customers) == 10

    revenues = [
        item["total_revenue"] for item in customers
    ]

    assert revenues == sorted(revenues, reverse=True)

    assert customers[0]["total_revenue"] == 13440.0


def test_customer_purchase_frequency():
    frequency = get_customer_purchase_frequency()

    total_customers = sum(
        item["number_of_customers"] for item in frequency
    )

    assert total_customers == 93358


def test_repeat_customer_count():
    result = get_repeat_customer_count()

    assert result["total_customers"] == 93358
    assert result["one_time_customers"] == 90557
    assert result["repeat_customers"] == 2801
