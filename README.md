
# Book Review & Management API 

A robust, production-ready RESTful API built with **FastAPI** for managing books, authors, genres, and user reviews. This project features enterprise-grade architecture including strict Role-Based Access Control (RBAC), database migrations, cloud image uploads, rate limiting, and an automated CI/CD testing pipeline.

## Key Features

*   **Role-Based Access Control (RBAC):** 4-tier user hierarchy (Public, User, Staff, Admin) with granular permission guarding.
*   **Complex Relational Database:** Advanced SQLAlchemy ORM implementation featuring many-to-many relationships (Books to Authors/Genres, User saved collections, Review likes) and self-referential tables (nested review replies).
*   **Security First:** Password hashing with `bcrypt`, stateless JWT authentication, and DDoS/brute-force protection via `slowapi` rate limiting.
*   **Cloud Integrations:** Direct image uploading to Cloudinary for book covers.
*   **Database Version Control:** Fully configured `Alembic` setup for safe, version-controlled database schema migrations.
*   **Environment Management:** Strict environment variable validation on startup using `pydantic-settings`.
*   **CI/CD Pipeline:** Fully automated testing suite via GitHub Actions that boots an isolated SQLite database and runs `pytest` on every push.

## Tech Stack

*   **Framework:** FastAPI
*   **Language:** Python 3.13
*   **Database:** PostgreSQL (Production) / SQLite (Testing)
*   **ORM:** SQLAlchemy
*   **Migrations:** Alembic
*   **Data Validation:** Pydantic V2
*   **Testing:** Pytest & HTTPX
*   **Authentication:** Python-JOSE (JWT) & Passlib (Bcrypt)

## Database Schema
<img width="2270" height="1608" alt="supabase-schema-ebmvqpzjmcthhmqxmoas" src="https://github.com/user-attachments/assets/e9cc5a2f-854d-4828-b36b-942b0d83eb68" />


## API Documentation

FastAPI automatically generates interactive OpenAPI documentation. Once the server is running, you can access:

* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`



## Local Setup & Installation

You can run this project using either **Docker (Recommended)** or a **Standard Python Environment**.

### Option A: Run with Docker (Recommended)

This method requires [Docker](https://docs.docker.com/get-docker/) and Docker Compose to be installed on your machine.

**1. Clone the repository**
```bash
git clone https://github.com/Anish-xii/bookreveal-backend.git
cd bookreveal-backend
```

**2. Environment Configuration**
Create a `.env` file in the root directory. You can use the variables outlined in the Standard Environment setup below.

**3. Build and Start the Containers**

```bash
docker-compose up --build
```

*Note: The Docker Compose setup automatically spins up the PostgreSQL database, applies all Alembic migrations, and starts the FastAPI server.*

The API will be immediately available at `http://localhost:8000/docs`.

---

### Option B: Standard Python Environment

**1. Clone the repository**

```bash
git clone [https://github.com/Anish-xii/bookreveal-backend.git](https://github.com/Anish-xii/bookreveal-backend.git)
cd bookreveal-backend
```

**2. Create a Virtual Environment & Install Dependencies**

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Environment Configuration**
Create a `.env` file in the root directory and add the following variables:

```env
# Core API Config
PROJECT_NAME="Book Review API"
VERSION="1.0.0"

# Database Configuration (PostgreSQL recommended)
DATABASE_URL=postgresql://user:password@localhost:5432/bookdb

# Security
SECRET_KEY=your_super_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Cloudinary (For image uploads)
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

**4. Run Database Migrations**
Initialize the database tables using Alembic:

```bash
alembic upgrade head
```

**5. Start the Server**

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.


## Testing

This project uses an isolated, in-memory SQLite database for blazing-fast, conflict-free testing.

To run the complete test suite:

```bash
python -m pytest
```



