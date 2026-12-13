
import pytest

from app.ai.tools import calculate_top_performer


def test_top_product():
    data = [
        {"product": "Laptop", "total_revenue": 2400.0},
        {"product": "Monitor", "total_revenue": 300.0},
        {"product": "Mouse", "total_revenue": 25.0}
    ]

    result = calculate_top_performer(data)

    assert result["name"] == "Laptop"
    assert result["total_revenue"] == 2400.0


def test_top_region():
    data = [
        {"region": "North", "total_revenue": 1225.0},
        {"region": "South", "total_revenue": 1280.0},
        {"region": "West", "total_revenue": 300.0}
    ]

    result = calculate_top_performer(data)

    assert result["name"] == "South"
    assert result["total_revenue"] == 1280.0


def test_top_customer():
    data = [
        {"name": "Bob", "total_revenue": 1280.0},
        {"name": "Alice", "total_revenue": 1225.0},
        {"name": "Charlie", "total_revenue": 300.0}
    ]

    result = calculate_top_performer(data)

    assert result["name"] == "Bob"
    assert result["total_revenue"] == 1280.0


def test_empty_data():
    result = calculate_top_performer([])

    assert result == {"error": "No business data available"}


def test_equal_revenue():
    data = [
        {"name": "Bob", "total_revenue": 1000.0},
        {"name": "Alice", "total_revenue": 1000.0}
    ]

    result = calculate_top_performer(data)

    assert result["name"] in ["Bob", "Alice"]
    assert result["total_revenue"] == 1000.0
