from app.ai.graph import ask_with_graph

# Test 1: Supported question
print("\n--- SUPPORTED QUESTION ---")
answer = ask_with_graph("Which product generates the most revenue?")
print(answer)

# Test 2: Unsupported question
print("\n--- UNSUPPORTED QUESTION ---")
answer = ask_with_graph("What's the weather today?")
print(answer)

from unittest.mock import patch

print("\n--- DATABASE FAILURE TEST ---")

with patch(
    "app.ai.graph.execute_tool",
    side_effect=Exception("Simulated database failure")
):
    answer = ask_with_graph(
        "Which product generates the most revenue?"
    )

print(answer)