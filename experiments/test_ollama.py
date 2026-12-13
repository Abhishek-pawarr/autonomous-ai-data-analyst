import ollama

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "Explain average order value in simple terms."
        }
    ]
)

print(response["message"]["content"])