from app.ai.tools import choose_tool

questions = [
    "Which product generates the most revenue?",
    "Which region generates the most revenue?",
    "Who are our top customers?"
]

for question in questions:
    selected_tool = choose_tool(question)

    print("Question:", question)
    print("Selected tool:", selected_tool)
    print("-------------------------")