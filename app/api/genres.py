# app/api/genres.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.models import Genre, User
from app.schemas.schemas import GenreRequest, GenreResponse
from app.api.deps import require_staff_or_admin, prevent_demo_delete

router = APIRouter(prefix="/genres", tags=["Genres"])


@router.get("", response_model=List[GenreResponse])
def get_genres(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Public: Get all genres."""
    return db.query(Genre).offset(skip).limit(limit).all()


@router.post("", response_model=GenreResponse, status_code=status.HTTP_201_CREATED)
def create_genre(
        request: GenreRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Only Staff or Admins can create a genre."""
    # Check if genre already exists
    existing = db.query(Genre).filter(Genre.name == request.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Genre already exists")

    new_genre = Genre(name=request.name)
    db.add(new_genre)
    db.commit()
    db.refresh(new_genre)
    return new_genre


@router.put("/{genre_id}", response_model=GenreResponse)
def update_genre(
        genre_id: int,
        request: GenreRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Update a genre name."""
    genre = db.query(Genre).filter(Genre.id == genre_id).first()
    if not genre:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")

    genre.name = request.name
    db.commit()
    db.refresh(genre)
    return genre


@router.delete("/{genre_id}", status_code=status.HTTP_200_OK)
def delete_genre(
        genre_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(prevent_demo_delete)
):
    """Protected: Delete a genre. Prevent deletion if linked to books."""
    genre = db.query(Genre).filter(Genre.id == genre_id).first()
    if not genre:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")

    # Prevent deletion if books are using this genre
    if len(genre.books) > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete genre because it is linked to existing books."  # Exact text from test
        )

    db.delete(genre)
    db.commit()
    return {"message": "Genre deleted successfully"}