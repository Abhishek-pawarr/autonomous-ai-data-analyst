
from app.database.connection import check_database_connection


def test_database_connection():
    result = check_database_connection()
    assert result == 1
