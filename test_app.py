import pytest
from app import app, greet

@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_greet_function():
    """Test the greet function directly."""
    assert greet("Alice") == "Hello, Alice!"
    assert greet("Bob") == "Hello, Bob!"

def test_greet_endpoint_with_name(client):
    """Test the /greet endpoint with a name parameter."""
    response = client.get("/greet?name=Alice")
    assert response.status_code == 200
    assert response.json == {"message": "Hello, Alice!"}

def test_greet_endpoint_default(client):
    """Test the /greet endpoint without a name parameter (defaults to World)."""
    response = client.get("/greet")
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}

def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}
