# InsightAI — AI-Powered Data Analyst

InsightAI is an AI-assisted business analytics application that combines Python, SQL, PostgreSQL, LangGraph and Large Language Models (LLMs) to answer natural-language questions about e-commerce business data.

The application uses the **Brazilian E-Commerce Public Dataset by Olist**, containing approximately 1.56 million records across nine CSV files. It retrieves business metrics from PostgreSQL, processes results using Python analytics tools, and generates concise explanations using a locally hosted Qwen2.5 3B model through Ollama.

## Project Highlights

- **1.56 million imported records** across nine Olist dataset tables.
- **Business analytics** covering product categories, Brazilian states, delivery performance and customer purchasing frequency.
- **AI-assisted analytics** through natural-language questions.
- **LangGraph workflow** for tool selection, database retrieval, analysis and error handling.
- **Local LLM integration** using Qwen2.5 3B and Ollama.
- **REST API** built with FastAPI.
- **Interactive dashboard** developed with Streamlit and Plotly.
- **Automated testing** using Pytest.

## Dashboard Preview

![InsightAI Dashboard](screenshots/insightai-dashboard.png)

## Features

### Business Analytics

- Revenue by product category.
- Revenue by Brazilian state.
- Top customers by revenue.
- Average delivery time.
- Late delivery rates by state.
- Customer purchase frequency.
- Repeat versus one-time customer analysis.

### AI-Assisted Analytics

Users can ask natural-language questions such as:

- Which product category generates the highest revenue?
- Which Brazilian state generates the most revenue?
- What is the average delivery time?
- Which states have the highest late delivery percentage?
- Who are the top 10 customers?
- How many customers made repeat purchases?

The current agent uses keyword-based routing to select predefined analytics tools. The LLM generates explanations based on retrieved database results.

### Interactive Dashboard

The Streamlit dashboard presents business KPIs, revenue charts, delivery metrics, customer purchasing patterns and an AI question-answering interface.

## Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The dataset contains nine CSV files:

| Dataset table | Records |
|---|---:|
| Customers | 99,441 |
| Geolocation | 1,000,163 |
| Orders | 99,441 |
| Order items | 112,650 |
| Order payments | 103,886 |
| Order reviews | 99,224 |
| Products | 32,951 |
| Sellers | 3,095 |
| Category translation | 71 |
| **Total** | **1,560,922** |

The dataset contains historical Brazilian e-commerce transactions. Monetary values are reported in Brazilian Real (BRL).

The dataset is not included in this repository. Download it separately from Kaggle:

[Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

## Architecture

```text
                 User
                   |
                   v
          Streamlit Dashboard
                   |
                   v
               FastAPI
                   |
                   v
          LangGraph Workflow
                   |
             Keyword-Based
              Tool Routing
                   |
                   v
            Analytics Tools
                   |
             PostgreSQL
              /       \
             v         v
      InsightAI DB   Olist DB
                       |
                       v
                Olist Dataset
                       |
                       v
               Python Analytics
                       |
                       v
                Ollama / Qwen
                       |
                       v
              Generated Insights
                       |
                       v
                     User
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Database | PostgreSQL 16 |
| Database Access | SQLAlchemy, Psycopg |
| Backend | FastAPI, Uvicorn |
| AI Workflow | LangGraph |
| Language Model | Qwen2.5 3B |
| LLM Runtime | Ollama |
| Data Analysis | Pandas, NumPy |
| Dashboard | Streamlit, Plotly |
| Testing | Pytest, HTTPX |
| Infrastructure | Docker, Docker Compose |

## Project Structure

```text
autonomous-ai-data-analyst/
│
├── app/
│   ├── ai/
│   │   ├── agent.py
│   │   ├── graph.py
│   │   ├── llm.py
│   │   └── tools.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── olist_connection.py
│   │
│   ├── services/
│   │   ├── analytics.py
│   │   └── olist_analytics.py
│   │
│   └── main.py
│
├── scripts/
│   ├── check_olist_db.py
│   └── load_olist_data.py
│
├── experiments/
├── tests/
├── dashboard.py
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

Install the following:

- Python 3.12
- Docker Desktop
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/Abhishek-pawarr/autonomous-ai-data-analyst.git

cd autonomous-ai-data-analyst
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file by copying the example:

```powershell
Copy-Item .env.example .env
```

Update the connection settings if you change the default local PostgreSQL credentials.

### 5. Start PostgreSQL

```bash
docker compose up -d
```

Docker Compose creates the original `insightai` database.

### 6. Create the Olist database

Open another PowerShell terminal and run:

```powershell
docker exec insightai-db psql -U insightuser -d postgres -c "CREATE DATABASE insightai_olist;"
```

If the database already exists, you can skip this step.

### 7. Download and extract the Olist dataset

Download the dataset from Kaggle and extract its nine CSV files into:

```text
D:\insight_ai_chatbot
```

The folder should contain all nine CSV files expected by `scripts/load_olist_data.py`.

If you use another folder, update `DATA_FOLDER` in that script.

### 8. Load the Olist dataset

Run:

```powershell
python scripts/check_olist_db.py
python scripts/load_olist_data.py
```

The loader imports the CSV files into the `insightai_olist` PostgreSQL database in chunks.

### 9. Set up Ollama

Download the model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running locally.

### 10. Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 11. Start the Streamlit dashboard

Open a second terminal, activate the virtual environment and run:

```bash
streamlit run dashboard.py
```

Dashboard:

http://localhost:8501

## API Endpoints

The FastAPI application exposes analytics endpoints for both the original sample database and the Olist dataset.

Olist endpoints include:

| Endpoint | Description |
|---|---|
| `/analytics/olist/summary` | Overall business summary |
| `/analytics/olist/revenue-by-category` | Revenue by product category |
| `/analytics/olist/revenue-by-state` | Revenue by Brazilian state |
| `/analytics/olist/delivery` | Delivery performance |
| `/analytics/olist/delivery-by-state` | Delivery performance by state |
| `/analytics/olist/top-customers` | Top customers by revenue |
| `/analytics/olist/purchase-frequency` | Customer purchase frequency |
| `/analytics/olist/repeat-customers` | Repeat customer metrics |
| `/agent/ask` | AI-assisted natural-language analytics |

Explore the complete API through the FastAPI Swagger documentation at `/docs`.

## Running Tests

Run the automated test suite:

```bash
python -m pytest -v
```

## Current Limitations

- Tool selection uses keyword-based routing rather than autonomous LLM-based tool selection.
- The LLM runs locally through Ollama and requires the Qwen2.5 3B model.
- The project is currently a local development prototype, not a production deployment.
- The Olist dataset must be downloaded and imported separately.
- Analytics definitions depend on the order-status and date filters used by individual queries.

## Future Improvements

- Implement dynamic LLM-based tool selection.
- Expand natural-language SQL analytics.
- Improve data validation and consistency across analytics.
- Add more comprehensive integration tests.
- Improve response validation and deterministic numerical reporting.
- Introduce authentication and production deployment.
- Add monitoring and observability.

## Author

**Abhishek Pawar**

MSc Data Science | AI & Machine Learning | Python | Agentic AI

GitHub: [Abhishek Pawar](https://github.com/Abhishek-pawarr)
