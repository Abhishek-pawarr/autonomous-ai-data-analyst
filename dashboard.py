
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="InsightAI",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# Dashboard heading
st.title("📊 InsightAI")
st.caption("Autonomous AI Data Analyst")

# Fetch data from FastAPI
try:
    health = requests.get(f"{API_URL}/health", timeout=5)
    health.raise_for_status()

    products_response = requests.get(
        f"{API_URL}/analytics/revenue-by-product",
        timeout=10
    )
    products_response.raise_for_status()

    regions_response = requests.get(
        f"{API_URL}/analytics/revenue-by-region",
        timeout=10
    )
    regions_response.raise_for_status()

    customers_response = requests.get(
        f"{API_URL}/analytics/revenue-by-customer",
        timeout=10
    )
    customers_response.raise_for_status()

    monthly_response = requests.get(
    f"{API_URL}/analytics/monthly-trend",
    timeout=10
)
    monthly_response.raise_for_status()

    summary_response = requests.get(
        f"{API_URL}/analytics/summary",
        timeout=10
    )
    summary_response.raise_for_status()

    products = products_response.json()["results"]
    regions = regions_response.json()["results"]
    customers = customers_response.json()["results"]
    summary = summary_response.json()
    monthly_data = monthly_response.json()["results"]
    monthly_df = pd.DataFrame(monthly_data)

except requests.exceptions.RequestException as error:
    st.error(f"Could not retrieve data from FastAPI: {error}")
    st.stop()

st.success("Connected to InsightAI backend")

# Convert API results into DataFrames
products_df = pd.DataFrame(products)
regions_df = pd.DataFrame(regions)
customers_df = pd.DataFrame(customers)

# Calculate KPIs
# Calculate top-performing product
best_product_row = products_df.loc[
    products_df["total_revenue"].idxmax()
]

best_product = best_product_row["product"]

# Display business KPIs
st.header("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"€{summary['total_revenue']:,.2f}"
)

col2.metric(
    "Total Orders",
    summary["total_orders"]
)

col3.metric(
    "Total Customers",
    summary["total_customers"]
)

col4.metric(
    "Average Order Value",
    f"€{summary['average_order_value']:,.2f}"
)

st.info(f"Top revenue-generating product: {best_product}")

st.header("Monthly Revenue Trend")

if not monthly_df.empty:
    monthly_chart = px.line(
        monthly_df,
        x="month",
        y="total_revenue",
        markers=True,
        title="Monthly Revenue Over Time",
        labels={
            "month": "Month",
            "total_revenue": "Revenue (€)"
        }
    )

    st.plotly_chart(
        monthly_chart,
        use_container_width=True
    )
else:
    st.info("No monthly revenue data available.")



# AI Chat Assistant
st.header("🤖 Ask InsightAI")
st.caption("Ask questions about your business data in natural language.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept a new question
if prompt := st.chat_input("Ask about products, customers, or regions..."):

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("InsightAI is analyzing your data..."):
            try:
                response = requests.post(
                    f"{API_URL}/agent/ask",
                    json={"question": prompt},
                    timeout=180
                )

                response.raise_for_status()

                answer = response.json()["answer"]

            except requests.exceptions.RequestException as error:
                answer = f"Sorry, I couldn't process your question: {error}"

            except (KeyError, ValueError):
                answer = "Sorry, I received an unexpected response from the API."

        st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
