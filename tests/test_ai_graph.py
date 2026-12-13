
from unittest.mock import patch

from app.ai.graph import ask_with_graph


@patch("app.ai.graph.analyze_with_llm")
@patch("app.ai.graph.execute_tool")
def test_product_question(mock_execute, mock_llm):
    mock_execute.return_value = [
        {"product": "Laptop", "total_revenue": 2400.0},
        {"product": "Monitor", "total_revenue": 300.0}
    ]

    mock_llm.return_value = "Laptop generates the highest revenue."

    answer = ask_with_graph(
        "Which product generates the highest revenue?"
    )

    assert "Laptop" in answer
    mock_execute.assert_called_once_with("product")
    mock_llm.assert_called_once()


@patch("app.ai.graph.analyze_with_llm")
@patch("app.ai.graph.execute_tool")
def test_region_question(mock_execute, mock_llm):
    mock_execute.return_value = [
        {"region": "South", "total_revenue": 1280.0},
        {"region": "North", "total_revenue": 1225.0}
    ]

    mock_llm.return_value = "South generates the most revenue."

    answer = ask_with_graph(
        "Which region generates the most revenue?"
    )

    assert "South" in answer
    mock_execute.assert_called_once_with("region")


@patch("app.ai.graph.analyze_with_llm")
@patch("app.ai.graph.execute_tool")
def test_customer_question(mock_execute, mock_llm):
    mock_execute.return_value = [
        {"name": "Bob", "total_revenue": 1280.0},
        {"name": "Alice", "total_revenue": 1225.0}
    ]

    mock_llm.return_value = "Bob generates the highest revenue."

    answer = ask_with_graph(
        "Which customer generates the highest revenue?"
    )

    assert "Bob" in answer
    mock_execute.assert_called_once_with("customer")


@patch("app.ai.graph.execute_tool")
def test_unsupported_question(mock_execute):
    answer = ask_with_graph(
        "What is the weather today?"
    )

    assert "currently answer questions" in answer
    mock_execute.assert_not_called()


@patch(
    "app.ai.graph.execute_tool",
    side_effect=Exception("Database connection failed")
)
def test_database_failure(mock_execute):
    answer = ask_with_graph(
        "Which product generates the highest revenue?"
    )

    assert "database error occurred" in answer