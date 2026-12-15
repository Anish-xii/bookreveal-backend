# app/api/authors.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.models import Author, User
from app.schemas.schemas import AuthorRequest, AuthorResponse
from app.api.deps import require_staff_or_admin, prevent_demo_delete

router = APIRouter(prefix="/authors", tags=["Authors"])

@router.get("", response_model=List[AuthorResponse])
def get_authors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Publicly accessible: Get a list of authors."""
    authors = db.query(Author).offset(skip).limit(limit).all()
    return authors

@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(
    request: AuthorRequest,
    db: Session = Depends(get_db),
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


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: Session = Depends(get_db)):
    """Public: Get a specific author by ID."""
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return author


@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(
        author_id: int,
        request: AuthorRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Update an author's details."""
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")

    author.name = request.name
    author.bio = request.bio
    author.dob = request.dob

    db.commit()
    db.refresh(author)
    return author


@router.delete("/{author_id}", status_code=status.HTTP_200_OK)
def delete_author(
        author_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(prevent_demo_delete)
):
    """Staff/Admin: Delete an author. Prevent deletion if linked to books."""
    author = db.query(Author).filter(Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")

    # SAFETY FEATURE: Check if author has any books
    if len(author.books) > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete author because they are linked to existing books."
        )

    db.delete(author)
    db.commit()
    return {"message": "Author deleted successfully"}