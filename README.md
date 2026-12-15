
# BookReveal — Book Discovery, Review & Library Management API

BookReveal is a full-stack book discovery and community review platform built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL (Supabase)**. Users can browse books by genre or author, rate and review titles, thread nested replies, like reviews, and curate personal reading lists—backed by strict Role-Based Access Control (RBAC) for staff content management and admin user moderation.

### Who is this for?
- **Readers & book communities:** Discover books, leave one verified rating/review per title, discuss via nested replies, and maintain a personal `My Books` shelf.
- **Content curators & admins:** Manage the catalog (books, authors, genres), upload cover imagery, moderate reviews, and manage user roles or account blocks.

---

## Live Links & Demo Access

- **Live Web App:** [https://bookreveal.vercel.app](https://bookreveal.vercel.app)
- **Interactive API Docs (Swagger):** [https://bookreveal-backend.vercel.app/docs](https://bookreveal-backend.vercel.app/docs)

> **📍Quick Staff Demo Login** *(use these credentials on the live app to test both reader features and staff catalog/content management without signing up)*:
> * **Email:** `xuser@g.com`
> * **Password:** `superNot_strong1221@`

---

## What It Does

- **Book Discovery, Search & Filtering:** Browse the full catalog with pagination, multi-field search (matching book titles or author names), genre filtering, and sorting by newest, title, or publication date—complete with computed average star ratings.
- **Personal Reading Shelf (`My Books`):** Authenticated users can save books to a personal collection, view their saved library, and add or remove titles at any time without duplicate entries.
- **Single-Review Integrity & Nested Discussions:** Users can rate (1–5 stars) and review each book once (and edit or delete their own review), while participating in unlimited threaded replies and toggling likes on reviews.
- **User Account & Profile Management:** Supports email/password registration, JWT authentication, username updates, and verified password changes.
- **Staff Catalog & Cover Management:** Staff and admins can create, update, and delete books, authors, and genres, upload book cover images directly to Cloudinary, and are automatically blocked from deleting authors or genres still linked to existing books.
- **Hierarchical Moderation & Role Controls:**
  - **Staff** can view normal user accounts, block/unblock disruptive readers, and remove inappropriate reviews or replies.
  - **Admins** have full visibility across all accounts, can create staff accounts directly, promote/demote users between `user` and `staff`, and manage platform-wide blocks (with safeguards preventing staff from blocking admins or admins from blocking/demoting fellow admins).

---

## Tech Stack

- **Framework:** FastAPI (Python 3.13)
- **Database & ORM:** PostgreSQL (Supabase) / SQLite (Testing) with SQLAlchemy & Alembic
- **Validation & Auth:** Pydantic v2, `python-jose` (JWT), `passlib` (`bcrypt`), `slowapi`
- **Media & Deployment:** Cloudinary, Vercel Serverless Functions
- **Testing:** Pytest & HTTPX

---

## Database Schema

<img width="2270" height="1608" alt="supabase-schema-ebmvqpzjmcthhmqxmoas" src="https://github.com/user-attachments/assets/e9cc5a2f-854d-4828-b36b-942b0d83eb68" />

---

## Project Structure

```text
bookreveal-backend/
├── app/
│   ├── api/            # FastAPI routers (auth, books, authors, genres, reviews, users, admin)
│   ├── core/           # Environment config (pydantic-settings), JWT security, rate limiter
│   ├── db/             # SQLAlchemy engine/session setup, ORM models, and seed scripts
│   ├── schemas/        # Pydantic v2 request and response validation models
│   ├── tests/          # Pytest integration suite (auth, RBAC, reviews, safeguards)
│   └── main.py         # FastAPI application entrypoint and CORS configuration
├── alembic/            # Database schema migration scripts
├── vercel.json         # Vercel Python serverless routing and region config
├── requirements.txt
└── README.md
```

---

## API Overview

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | Public | Register a new reader account |
| `POST` | `/api/auth/login` | Public | Authenticate and receive a JWT access token |
| `GET` | `/api/books` | Public | List books with authors, genres, and average ratings |
| `GET` | `/api/books/{id}` | Public | Get detailed book metadata |
| `POST` | `/api/books` | Staff / Admin | Add a new book to the catalog |
| `PUT` / `DELETE` | `/api/books/{id}` | Staff / Admin | Update or delete an existing book |
| `GET` | `/api/books/{id}/reviews` | Public | Fetch top-level reviews, nested replies, and like counts |
| `POST` | `/api/reviews` | Authenticated | Post a single top-level review (with rating) or a nested reply |
| `PUT` / `DELETE` | `/api/reviews/{id}` | Owner / Admin | Edit own review or delete a review/reply |
| `POST` | `/api/reviews/{id}/like` | Authenticated | Toggle like on a review |
| `GET` / `POST` / `DELETE` | `/api/user/mybooks` | Authenticated | View, save, or remove books in personal collection |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/authors` & `/api/genres` | Public / Staff | Browse or manage authors and genres (with linked-book safeguards) |
| `GET` / `PATCH` | `/api/admin/users` | Admin | List users, promote/demote roles, or block/unblock accounts |

---

## Running Locally

**1. Clone the repository**

```bash
git clone [https://github.com/Anish-xii/bookreveal-backend.git](https://github.com/Anish-xii/bookreveal-backend.git)
cd bookreveal-backend
```


**2. Create and activate a virtual environment**

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

```

**3. Install dependencies**

```bash
pip install -r requirements.txt

```

**4. Create a `.env` file in the project root**

```env
PROJECT_NAME="BookReveal API"
VERSION="1.0.0"

DATABASE_URL=postgresql://user:password@localhost:5432/bookdb

SECRET_KEY=change-this-to-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

```

**5. Run database migrations & start the server**

```bash
alembic upgrade head
uvicorn app.main:app --reload

```

Once running, open `http://127.0.0.1:8000/docs` to test endpoints interactively.

---

## Running Tests

The test suite uses an isolated SQLite database so you can verify auth, RBAC, review constraints, and deletion safeguards locally without touching production data:

```bash
python -m pytest -v

```



### Two Quick Things to Fill In Before Committing
1. Replace `<your-backend-project>.vercel.app/docs` under **Live Links & Demo Access** with your actual backend Vercel URL.
2. Replace `<your-demo-staff-password>` with the real password for `staff1@test.com` (make sure `staff1@test.com` exists in your live Supabase database with `role = 'staff'`).



