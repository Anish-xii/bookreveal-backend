import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from datetime import date

from app.main import app
from app.db.database import Base, get_db
from app.db.models import User, UserRole, Author, Genre, Book
from app.core.security import get_password_hash, create_access_token

# Use an in-memory SQLite database for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for every single test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Override the dependency to use our test database."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    app.state.limiter.reset()

    with TestClient(app) as test_client:
        yield test_client


# --- AUTHENTICATION FIXTURES ---

def create_test_user(db, email, role):
    """Helper to create users directly in DB to avoid rate limits."""
    user = User(username=email.split("@")[0], email=email, password=get_password_hash("password123"), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def normal_user_token(db_session):
    user = create_test_user(db_session, "user@test.com", UserRole.user)
    token = create_access_token(data={"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}, user


@pytest.fixture
def staff_token(db_session):
    user = create_test_user(db_session, "staff@test.com", UserRole.staff)
    token = create_access_token(data={"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}, user


@pytest.fixture
def admin_token(db_session):
    user = create_test_user(db_session, "admin@test.com", UserRole.admin)
    token = create_access_token(data={"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}, user


# --- SEED DATA FIXTURES ---

@pytest.fixture
def seed_data(db_session):
    """Pre-loads the database with an Author, Genre, and Book for testing."""
    author = Author(name="Frank Herbert", bio="Sci-fi legend", dob=date(1920, 10, 8))
    genre = Genre(name="Science Fiction")
    db_session.add_all([author, genre])
    db_session.commit()

    book = Book(
        title="Dune", description="Spice must flow", pages=412,
        published_date=date(1965, 8, 1), cover_image="url",
        authors=[author], genres=[genre]
    )
    db_session.add(book)
    db_session.commit()
    return {"author_id": author.id, "genre_id": genre.id, "book_id": book.id}