# app/api/books.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response, UploadFile, File
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import asc, desc, or_
from typing import List, Optional

from app.db.database import get_db
from app.db.models import Book, Author, Genre, User, Review
from app.schemas.schemas import BookRequest, BookResponse, ReviewResponse
from app.api.deps import require_staff_or_admin, prevent_demo_delete
from app.core.cloud_storage import upload_image_to_cloud

router = APIRouter(prefix="/books", tags=["Books"])

def attach_average_rating(book: Book) -> Book:
    ratings = [r.rating for r in book.reviews if r.parent_id is None and r.rating is not None]
    book.averageRating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0
    return book


@router.get("", response_model=List[BookResponse])
def get_books(
    response: Response,
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    genre: Optional[str] = None,
    genre_id: Optional[int] = None,
    sort_by: str = Query("created_at", pattern="^(created_at|title|published_date)$"),
    order: str = Query("desc", pattern="^(asc|desc)$")
):
    """Public: Get books with advanced filtering, sorting, and hidden pagination."""
    query = db.query(Book).options(
        selectinload(Book.authors),
        selectinload(Book.genres),
        selectinload(Book.reviews),
    )

    # 1. Searching & Filtering (search matches book title OR author name)
    if search:
        query = query.filter(
            or_(
                Book.title.ilike(f"%{search}%"),
                Book.authors.any(Author.name.ilike(f"%{search}%")),
            )
        )
    if genre:
        query = query.filter(Book.genres.any(Genre.name.ilike(genre)))
    if genre_id:
        query = query.filter(Book.genres.any(id=genre_id))

    # 2. Total Count Header
    total_count = query.count()
    response.headers["X-Total-Count"] = str(total_count)

    # 3. Sorting
    sort_column = getattr(Book, sort_by)
    if order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # 4. Pagination + compute averageRating
    books = query.offset(skip).limit(limit).all()
    return [attach_average_rating(b) for b in books]


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Public: Get details of a single book."""
    book = (
    db.query(Book)
    .options(
        selectinload(Book.authors),
        selectinload(Book.genres),
        selectinload(Book.reviews),
    )
    .filter(Book.id == book_id)
    .first()
    )
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return attach_average_rating(book)


@router.get("/{book_id}/reviews", response_model=List[ReviewResponse])
def get_book_reviews(book_id: int, db: Session = Depends(get_db)):
    """Public: Get top-level reviews and nested replies for a book."""
    reviews = (
    db.query(Review)
    .options(
        selectinload(Review.user),
        selectinload(Review.replies).selectinload(Review.user),
        selectinload(Review.liked_by),
    )
    .filter(Review.book_id == book_id, Review.parent_id.is_(None))
    .order_by(desc(Review.created_at))
    .all()
    )
    for r in reviews:
        r.likesCount = len(r.liked_by)
    return reviews


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
        request: BookRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Create a new book and link existing authors and genres."""

    # 1. Fetch the requested Authors and Genres from the DB
    authors = db.query(Author).filter(Author.id.in_(request.author_ids)).all()
    genres = db.query(Genre).filter(Genre.id.in_(request.genre_ids)).all()

    # Optional: Verify that all requested IDs were actually found
    if len(authors) != len(request.author_ids):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="One or more Author IDs are invalid.")
    if len(genres) != len(request.genre_ids):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="One or more Genre IDs are invalid.")

    # 2. Create the base Book object
    new_book = Book(
        title=request.title,
        description=request.description,
        pages=request.pages,
        published_date=request.published_date,
        cover_image=request.cover_image
    )

    # 3. Link the relationships!
    # SQLAlchemy automatically handles the pivot tables (book_authors, book_genres)
    new_book.authors.extend(authors)
    new_book.genres.extend(genres)

    # 4. Save to database
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


@router.post("/{book_id}/cover", response_model=BookResponse, status_code=status.HTTP_200_OK)
async def upload_book_cover(
        book_id: int,
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Staff/Admin: Upload a cover image file for a book."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File must be an image")

    # Read the file and upload to Cloudinary
    file_bytes = await file.read()
    secure_url = upload_image_to_cloud(file_bytes, folder="book_covers")

    # Update the database record
    book.cover_image = secure_url
    db.commit()
    db.refresh(book)

    return book

@router.put("/{book_id}", response_model=BookResponse)
def update_book(
        book_id: int,
        request: BookRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(require_staff_or_admin)
):
    """Protected: Update a book and its relationships."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    # Update standard fields
    book.title = request.title
    book.description = request.description
    book.pages = request.pages
    book.published_date = request.published_date
    book.cover_image = request.cover_image

    # Update Many-to-Many relationships
    authors = db.query(Author).filter(Author.id.in_(request.author_ids)).all()
    genres = db.query(Genre).filter(Genre.id.in_(request.genre_ids)).all()

    book.authors = authors
    book.genres = genres

    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_200_OK)
def delete_book(
        book_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(prevent_demo_delete)
):
    """Protected: Delete a book. Cascades to reviews and pivot tables."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    db.delete(book)
    db.commit()
    return {"message": "Book and all related data deleted successfully"}  # Matches api.test.js exactly