from app.ai.tools import choose_tool, execute_tool

question = "Which product generates the most revenue?"

selected_tool = choose_tool(question)

results = execute_tool(selected_tool)

print("Selected tool:", selected_tool)
print("Database results:", results)