
import ollama
import json

# Connect explicitly to the local Ollama server.
client = ollama.Client(host="http://127.0.0.1:11434")

MODEL_NAME = "qwen2.5:3b"


def ask_llm(question: str) -> str:
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response["message"]["content"]


def analyze_with_llm(question: str, data) -> str:
    prompt = f"""
    You are InsightAI, an AI business analyst.

    User question:
    {question}

    Actual business data retrieved from the database:
    {json.dumps(data, indent=2, default=str)}

    Instructions:
    1. Use only the business data provided below.
    2. Olist monetary values are in Brazilian real (BRL), not EUR.
    3. Report numerical values exactly as provided.
    4. Do not invent totals, percentages, or calculations.
    5. Do not change or estimate database values.
    6. Do not describe customers as insignificant, valuable,
       loyal, inactive, or at risk. The data does not establish
       these characteristics.
    7. Do not make assumptions about customer behaviour,
       purchasing intent, profit, inventory, or demand.
    8. Do not make marketing or business recommendations
       unless the user explicitly requests them.
    9. When reporting rankings, identify the highest value
       clearly and include the supporting figures.
    10. Keep the answer concise and factual.
    11. If information is insufficient, explicitly say so.
    12. Preserve the exact order of ranked records provided.
    13. Never reorder, remove, duplicate, or invent customer records.
    """

    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]
