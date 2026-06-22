from fastapi import FastAPI
from app.db.database import engine, Base

# This will create your database tables based on your SQLAlchemy models.
# (We will define the models in the next step).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Book Review & Management API",
    description="API for managing books, authors, genres, user reviews, and collections.",
    version="1.0.0"
)

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "API is running"}

# We will include our routers here later like this:
# app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])