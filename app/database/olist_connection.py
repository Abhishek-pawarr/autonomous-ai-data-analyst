
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine

# Locate the project root (three levels above this file).
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load the .env file directly from the project root.
load_dotenv(PROJECT_ROOT / ".env")

OLIST_DATABASE_URL = os.getenv("OLIST_DATABASE_URL")

if not OLIST_DATABASE_URL:
    raise ValueError(
        "OLIST_DATABASE_URL is missing. "
        f"Check the .env file at: {PROJECT_ROOT / '.env'}"
    )

olist_engine = create_engine(
    OLIST_DATABASE_URL,
    pool_pre_ping=True
)
