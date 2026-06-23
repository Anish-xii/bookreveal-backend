# app/api/authors.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.models import Author, User
from app.schemas.schemas import AuthorRequest, AuthorResponse
from app.api.deps import require_staff_or_admin

router = APIRouter(prefix="/authors", tags=["Authors"])

@router.get("/", response_model=List[AuthorResponse])
def get_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Publicly accessible: Get a list of authors."""
    authors = db.query(Author).offset(skip).limit(limit).all()
    return authors

@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(
    request: AuthorRequest,
    db: Session = Depends(get_db),
    # By adding this, FastAPI automatically checks the token and roles before running this function!
    current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Only Staff or Admins can create an author."""
    new_author = Author(
        name=request.name,
        bio=request.bio,
        dob=request.dob
    )
    db.add(new_author)
    db.commit()
    db.refresh(new_author)
    return new_author