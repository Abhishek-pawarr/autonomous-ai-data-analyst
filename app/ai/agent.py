from app.ai.tools import choose_tool, execute_tool
from app.ai.llm import analyze_with_llm


def ask_insightai(question: str) -> str:

    # Step 1: Select the appropriate analytics tool
    selected_tool = choose_tool(question)

    # Step 2: Handle unsupported questions
    if selected_tool == "unknown":
        return "I couldn't identify the relevant analytics category. Please ask about products, regions, or customers."

    # Step 3: Retrieve actual business data
    data = execute_tool(selected_tool)

    # Step 4: Check for tool errors
    if isinstance(data, dict) and "error" in data:
        return "I couldn't retrieve the requested business data."

    # Step 5: Ask Qwen to analyze the retrieved data
    answer = analyze_with_llm(question, data)

    return answer