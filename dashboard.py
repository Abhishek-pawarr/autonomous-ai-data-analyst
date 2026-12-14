
import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="InsightAI | Olist Analytics",
    page_icon="📊",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

st.title("📊 InsightAI")
st.caption("AI-Powered E-Commerce Analytics | Brazilian Olist Dataset")

# --------------------------------------------------
# 2. API helper
# --------------------------------------------------

def get_api_data(endpoint):
    response = requests.get(
        f"{API_URL}{endpoint}",
        timeout=30
    )
    response.raise_for_status()
    return response.json()


# --------------------------------------------------
# 3. Retrieve Olist data
# --------------------------------------------------

try:
    health = get_api_data("/health")

    if health.get("status") != "healthy":
        st.error("InsightAI backend is not healthy.")
        st.stop()

    summary = get_api_data("/analytics/olist/summary")
    categories = get_api_data(
        "/analytics/olist/revenue-by-category"
    )["results"]

    states = get_api_data(
        "/analytics/olist/revenue-by-state"
    )["results"]

    delivery = get_api_data(
        "/analytics/olist/delivery"
    )["results"]

    delivery_states = get_api_data(
        "/analytics/olist/delivery-by-state"
    )["results"]

    top_customers = get_api_data(
        "/analytics/olist/top-customers?limit=10"
    )["results"]

    purchase_frequency = get_api_data(
        "/analytics/olist/purchase-frequency"
    )["results"]

    repeat_summary = get_api_data(
        "/analytics/olist/repeat-customers"
    )["results"]

except requests.exceptions.RequestException as error:
    st.error(f"Could not retrieve Olist data: {error}")
    st.stop()


st.success("Connected to InsightAI Olist backend")

# --------------------------------------------------
# 4. Prepare DataFrames
# --------------------------------------------------

categories_df = pd.DataFrame(categories)
states_df = pd.DataFrame(states)
delivery_states_df = pd.DataFrame(delivery_states)
customers_df = pd.DataFrame(top_customers)
frequency_df = pd.DataFrame(purchase_frequency)

# --------------------------------------------------
# 5. Business overview
# --------------------------------------------------

st.header("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"R${summary['total_revenue']:,.2f}"
)

col2.metric(
    "Delivered Orders",
    f"{summary['total_orders']:,}"
)

col3.metric(
    "Unique Customers",
    f"{summary['total_customers']:,}"
)

col4.metric(
    "Average Order Value",
    f"R${summary['average_order_value']:,.2f}"
)

# --------------------------------------------------
# 6. Revenue analytics
# --------------------------------------------------

st.header("Revenue Analytics")

left, right = st.columns(2)

with left:
    if not categories_df.empty:
        category_chart = px.bar(
            categories_df.head(10).sort_values(
                "total_revenue",
                ascending=True
            ),
            x="total_revenue",
            y="category",
            orientation="h",
            title="Top 10 Product Categories by Revenue",
            labels={
                "total_revenue": "Revenue (BRL)",
                "category": "Category"
            }
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True
        )

with right:
    if not states_df.empty:
        state_chart = px.bar(
            states_df.head(10).sort_values(
                "total_revenue",
                ascending=True
            ),
            x="total_revenue",
            y="state",
            orientation="h",
            title="Top 10 Brazilian States by Revenue",
            labels={
                "total_revenue": "Revenue (BRL)",
                "state": "State"
            }
        )

        st.plotly_chart(
            state_chart,
            use_container_width=True
        )

# --------------------------------------------------
# 7. Delivery analytics
# --------------------------------------------------

st.header("Delivery Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Average Delivery Time",
    f"{delivery['avg_delivery_days']:.2f} days"
)

col2.metric(
    "Delivered Orders",
    f"{delivery['total_delivered_orders']:,}"
)

col3.metric(
    "Late Orders",
    f"{delivery['late_orders']:,}"
)

col4.metric(
    "Late Delivery Rate",
    f"{delivery['late_delivery_percentage']:.2f}%"
)

st.subheader("Late Delivery Percentage by State")

if not delivery_states_df.empty:
    late_chart = px.bar(
        delivery_states_df.sort_values(
            "late_delivery_percentage",
            ascending=False
        ).head(10),
        x="state",
        y="late_delivery_percentage",
        title="Top 10 States by Late Delivery Percentage",
        labels={
            "state": "State",
            "late_delivery_percentage": "Late Deliveries (%)"
        }
    )

    st.plotly_chart(
        late_chart,
        use_container_width=True
    )

# --------------------------------------------------
# 8. Customer analytics
# --------------------------------------------------

st.header("Customer Analytics")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Repeat Customers",
    f"{repeat_summary['repeat_customers']:,}"
)

col2.metric(
    "One-Time Customers",
    f"{repeat_summary['one_time_customers']:,}"
)

col3.metric(
    "Total Customers",
    f"{repeat_summary['total_customers']:,}"
)

st.subheader("Customer Purchase Frequency")

if not frequency_df.empty:
    frequency_chart = px.bar(
        frequency_df,
        x="order_count",
        y="number_of_customers",
        title="Customers by Number of Delivered Orders",
        labels={
            "order_count": "Number of Orders",
            "number_of_customers": "Number of Customers"
        }
    )

    st.plotly_chart(
        frequency_chart,
        use_container_width=True
    )

# --------------------------------------------------
# 9. Top 10 customers
# --------------------------------------------------

st.subheader("Top 10 Customers by Revenue")

if not customers_df.empty:
    customers_display = customers_df.copy()

    customers_display.index = range(
        1,
        len(customers_display) + 1
    )

    customers_display.index.name = "Rank"

    st.dataframe(
        customers_display,
        use_container_width=True
    )

# --------------------------------------------------
# 10. AI Analyst Chat
# --------------------------------------------------

st.header("🤖 Ask InsightAI")

st.caption(
    "Ask questions about revenue, products, customers, "
    "regions, and delivery performance."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input(
    "Ask InsightAI about your e-commerce data..."
):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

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
                answer = (
                    f"Sorry, I couldn't process your question: {error}"
                )

            except (KeyError, ValueError):
                answer = (
                    "Sorry, I received an unexpected API response."
                )

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

# --------------------------------------------------
# 11. Footer
# --------------------------------------------------

st.divider()

st.caption(
    "InsightAI | Built with Python, FastAPI, PostgreSQL, "
    "LangGraph, Ollama, Streamlit and Plotly | "
    "Dataset: Brazilian E-Commerce Public Dataset by Olist"
)
