from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from app.ai.llm import analyze_with_llm
from app.ai.tools import (
    choose_tool,
    execute_tool,
    calculate_top_performer
)


class InsightState(TypedDict):
    question: str
    selected_tool: str
    data: Any
    top_performer: Any
    answer: str
    error: str


def select_tool_node(state: InsightState):
    selected_tool = choose_tool(state["question"])

    return {
        "selected_tool": selected_tool
    }


def route_after_selection(state: InsightState) -> str:
    supported_tools = {
    "product", "region", "customer",
    "category", "state", "delivery",
    "delivery_state", "top_customers",
    "purchase_frequency", "repeat_customers"
}

    if state["selected_tool"] in supported_tools:
        return "retrieve_data"

    return "handle_unknown"

def route_after_retrieval(state: InsightState) -> str:
    if state["error"]:
        return "handle_retrieval_error"

    return "analyze_data"


def handle_unknown_node(state: InsightState):
    return {
        "answer": (
            "I can currently answer questions about products, "
            "regions, and customers. Please rephrase your question."
        )
    }


def handle_retrieval_error_node(state: InsightState):
    return {
        "answer": (
            "I couldn't retrieve the business data because "
            "a database error occurred. Please try again."
        )
    }


def retrieve_data_node(state: InsightState):
    selected_tool = state["selected_tool"]

    try:
        data = execute_tool(selected_tool)

        if isinstance(data, dict) and "error" in data:
            return {
                "data": [],
                "top_performer": {},
                "error": data["error"]
            }

        top_performer = calculate_top_performer(data)

        return {
            "data": data,
            "top_performer": top_performer,
            "error": ""
        }

    except Exception as e:
        return {
            "data": [],
            "top_performer": {},
            "error": str(e)
        }






def analyze_data_node(state: InsightState):
    question = state["question"]
    selected_tool = state["selected_tool"]
    data = state["data"]
    top_performer = state["top_performer"]

    # 1. Revenue rankings: format verified Python results.
    if selected_tool in {
        "category", "state", "product", "region"
    }:
        if not top_performer:
            return {
                "answer": "I could not identify a highest-revenue result."
            }

        name = top_performer["name"]
        revenue = top_performer["total_revenue"]

        answer = (
            f"The highest-revenue result is {name}, "
            f"with product revenue of R${revenue:,.2f} BRL."
        )

        return {"answer": answer}

    # 2. Repeat-customer summary.
    elif selected_tool == "repeat_customers":
        total = data["total_customers"]
        repeat = data["repeat_customers"]
        one_time = data["one_time_customers"]

        repeat_percentage = (
            repeat / total * 100 if total else 0
        )

        answer = (
            f"Out of {total:,} customers, "
            f"{repeat:,} made repeat purchases and "
            f"{one_time:,} made only one purchase. "
            f"The repeat-customer rate is "
            f"{repeat_percentage:.2f}%."
        )

        return {"answer": answer}

    # 3. Overall delivery performance.
    elif selected_tool == "delivery":
        total = data["total_delivered_orders"]
        late = data["late_orders"]
        on_time = data["on_time_orders"]
        average_days = data["avg_delivery_days"]
        late_percentage = data["late_delivery_percentage"]

        answer = (
            f"Among {total:,} delivered orders with valid dates, "
            f"{on_time:,} were delivered on time and "
            f"{late:,} were late. "
            f"The late-delivery rate was {late_percentage:.2f}%. "
            f"Average delivery time was {average_days:.2f} days."
        )

        return {"answer": answer}

    # 4. Top customers: preserve database ranking.
    elif selected_tool == "top_customers":
        analysis_data = {
            "verified_customer_ranking": data
        }

    # 5. Other analytics: use the LLM for explanations.
    else:
        analysis_data = {
            "records": data
        }

    answer = analyze_with_llm(question, analysis_data)

    return {"answer": answer}


def build_insight_graph():
    # Create the graph
    workflow = StateGraph(InsightState)

    # Register the nodes
    workflow.add_node("select_tool", select_tool_node)
    workflow.add_node("retrieve_data", retrieve_data_node)
    workflow.add_node("analyze_data", analyze_data_node)
    workflow.add_node("handle_unknown", handle_unknown_node)
    workflow.add_node("handle_retrieval_error", handle_retrieval_error_node)

    # Connect the nodes
    workflow.add_edge(START, "select_tool")
    workflow.add_conditional_edges(
    "select_tool",
    route_after_selection,
    {
        "retrieve_data": "retrieve_data",
        "handle_unknown": "handle_unknown"
    }
    )
    workflow.add_edge("handle_unknown", END)
    workflow.add_conditional_edges(
    "retrieve_data",
    route_after_retrieval,
    {
        "analyze_data": "analyze_data",
        "handle_retrieval_error": "handle_retrieval_error"
    }
    )
    workflow.add_edge("handle_retrieval_error", END)
    workflow.add_edge("analyze_data", END)

    # Compile the graph
    return workflow.compile()

def ask_with_graph(question: str) -> str:
    graph = build_insight_graph()

    initial_state = {
        "question": question,
        "selected_tool": "",
        "data": [],
        "top_performer": {},
        "answer": "",
        "error": ""
    }

    result = graph.invoke(initial_state)

    return result["answer"]