from app.ai.agent import ask_insightai

questions = [
    "Which product generates the most revenue?",
    "Which region generates the most revenue?",
    "Who are our top customers?"
]

for question in questions:
    print("\nQUESTION:", question)

    answer = ask_insightai(question)

    print("\nINSIGHTAI ANSWER:")
    print(answer)

    print("\n" + "=" * 60)