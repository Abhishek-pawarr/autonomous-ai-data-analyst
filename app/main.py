from fastapi import FastAPI

app = FastAPI(
    title="InsightAI",
    description="Autonomous AI Data Analyst",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to InsightAI",
        "status": "running",
        "project": "Autonomous AI Data Analyst"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }