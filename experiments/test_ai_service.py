from app.ai.llm import ask_llm

question = "What is average order value?"

answer = ask_llm(question)

print(answer)