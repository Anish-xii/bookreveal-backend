# app/main.py
from fastapi import FastAPI, Request
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import engine, Base
from app.api import auth, authors, genres, books, reviews, user, admin
from sqlalchemy.exc import IntegrityError
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.rate_limit import limiter


app = FastAPI(
    title="Book Review & Management API",
    description="API for managing books, authors, genres, user reviews, and collections.",
    version="1.0.0",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    # In production, replace "*" with frontend URL like "https://myfrontend.com"
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"]
)

# Register the routers
app.include_router(auth.router, prefix="/api")
app.include_router(authors.router, prefix="/api")
app.include_router(genres.router, prefix="/api")
app.include_router(books.router, prefix="/api")
app.include_router(reviews.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "API is running"}

@app.exception_handler(IntegrityError)
async def sqlalchemy_integrity_error_handler(request: Request, exc: IntegrityError):
    """
    Catches unique constraint violations (like duplicate emails or genres)
    and turns them into clean 400 errors instead of crashing the server.
    """
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Data integrity error. This usually means you are trying to use an email or name that already exists."
        },
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error": exc.detail},
    )