from app.ai.tools import choose_tool, execute_tool
from app.ai.llm import analyze_with_llm

question = "Which product generates the most revenue?"

selected_tool = choose_tool(question)

data = execute_tool(selected_tool)

answer = analyze_with_llm(question, data)

print("\nINSIGHTAI ANALYSIS:")
print(answer)