import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base, get_db

# 1. Setup a separate testing database (SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create the test tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

# 2. Override the get_db dependency to use the test database
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# 3. Create the test client
client = TestClient(app)

# --- TESTS ---

def test_health_check():
    """Test if the server is running."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "API is running"}

def test_register_user():
    """Test user registration."""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "strongpassword123"
        }
    )
    assert response.status_code == 201
    assert "user_id" in response.json()

def test_login_user():
    """Test user login to get a JWT."""
    response = client.post(
        "/api/auth/login",
        data={
            "username": "test@example.com",
            "password": "strongpassword123"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_prevent_duplicate_email():
    """Test that users cannot register with an existing email."""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser2",
            "email": "test@example.com",
            "password": "password123"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"