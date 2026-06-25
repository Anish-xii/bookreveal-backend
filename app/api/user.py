# app/api/user.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.db.models import User, Book
from app.schemas.schemas import BookResponse
from app.api.deps import get_current_user
from app.core.security import get_password_hash, verify_password
from app.schemas.schemas import UpdateUsernameRequest, UpdatePasswordRequest

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/mybooks", response_model=List[BookResponse])
def get_my_books(current_user: User = Depends(get_current_user)):
    """Get the current user's saved books collection."""
    return current_user.saved_books


@router.post("/mybooks/{book_id}", status_code=status.HTTP_200_OK)
def add_to_my_books(
        book_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Add a specific book to the user's collection."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    # Check if the book is already in the collection to prevent duplicates
    if book in current_user.saved_books:
        return {"message": "Book is already in your collection"}

    current_user.saved_books.append(book)
    db.commit()
    return {"message": "Book added to collection successfully"}


@router.delete("/mybooks/{book_id}", status_code=status.HTTP_200_OK)
def remove_from_my_books(
        book_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Remove a specific book from the user's collection."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    if book not in current_user.saved_books:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book is not in your collection")

    current_user.saved_books.remove(book)
    db.commit()
    return {"message": "Book removed from collection successfully"}

@router.patch("/username", status_code=status.HTTP_200_OK)
def update_username(
    request: UpdateUsernameRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """All Users: Change username."""
    current_user.username = request.new_username
    db.commit()
    return {"message": "Username updated successfully", "new_username": current_user.username}


@router.patch("/password", status_code=status.HTTP_200_OK)
def update_password(
        request: UpdatePasswordRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """All Users: Change password (requires verification of old password)."""
    # 1. Verify old password
    if not verify_password(request.old_password, current_user.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect old password")

    # 2. Hash and save new password
    current_user.password = get_password_hash(request.new_password)
    db.commit()
    return {"message": "Password updated successfully"}