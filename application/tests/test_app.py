
import os
import sys

# Configure test database environment
os.environ.setdefault("DB_USER", "ci_user")
os.environ.setdefault("DB_PASSWORD", "ci_password")
os.environ.setdefault("DB_NAME", "ci_database")
os.environ.setdefault("DB_HOST", "localhost")
os.environ.setdefault("DB_PORT", "5432")

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from wsgi import app


def test_health_check():
    client = app.test_client()
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_home_page():
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["application"] == "Employee Management System"

