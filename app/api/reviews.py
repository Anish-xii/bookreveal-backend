# app/api/reviews.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload
from typing import List

from app.db.database import get_db
from app.db.models import Review, Book, User, UserRole
from app.schemas.schemas import ReviewCreateRequest, ReviewUpdateRequest, ReviewResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
        request: ReviewCreateRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Create a new review or a reply to an existing review."""
    book = db.query(Book).filter(Book.id == request.book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    if request.parent_id:
        parent = db.query(Review).filter(Review.id == request.parent_id).first()
        if not parent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Parent review not found")
        final_rating = None
    else:
        if not request.rating or request.rating < 1:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please select a star rating")
        final_rating = request.rating

    new_review = Review(
        content=request.content,
        rating=final_rating,
        parent_id=request.parent_id,
        user_id=current_user.id,
        book_id=request.book_id
    )

    db.add(new_review)
    db.commit()
    
    saved_review = (
        db.query(Review)
        .options(
            selectinload(Review.user),
            selectinload(Review.replies).selectinload(Review.user),
            selectinload(Review.liked_by),
        )
        .filter(Review.id == new_review.id)
        .first()
    )
    saved_review.likesCount = 0
    return saved_review
    
@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(
        review_id: int,
        request: ReviewUpdateRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Protected: Update a review (Only the owner can do this)."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")

    # Ensure the user editing the review is the one who wrote it
    if review.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to edit this review")

    # Apply updates if provided
    if request.content is not None:
        review.content = request.content
    if request.rating is not None:
        review.rating = request.rating

    db.commit()
    db.refresh(review)
    return review


@router.delete("/{review_id}", status_code=status.HTTP_200_OK)
def delete_review(
        review_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Delete a review (Owner or Admin/Staff only)."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")

    # Allow if the user owns the review OR if the user is staff/admin
    is_owner = review.user_id == current_user.id
    is_privileged = current_user.role in [UserRole.staff, UserRole.admin]

    if not (is_owner or is_privileged):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this review")

    db.delete(review)
    db.commit()
    return {"message": "Review deleted successfully"}


@router.post("/{review_id}/like", status_code=status.HTTP_200_OK)
def toggle_like_review(
        review_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Toggle a like on a review."""
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")

    if current_user in review.liked_by:
        review.liked_by.remove(current_user)
        action = "unliked"
    else:
        review.liked_by.append(current_user)
        action = "liked"

    db.commit()
    return {"message": f"Review {action} successfully", "liked": action == "liked"}