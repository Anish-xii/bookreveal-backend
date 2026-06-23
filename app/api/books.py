# app/api/books.py
from fastapi import APIRouter, Depends, HTTPException, status, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from typing import List, Optional

from app.db.database import get_db
from app.db.models import Book, Author, Genre, User
from app.schemas.schemas import BookRequest, BookResponse
from app.api.deps import require_staff_or_admin

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("/", response_model=List[BookResponse])
def get_books(
    response: Response, # Allows us to inject headers
    db: Session = Depends(get_db),
    # Query Parameters (frontend can ignore these, or append them like ?search=dune&limit=10)
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    genre_id: Optional[int] = None,
    sort_by: str = Query("created_at", pattern="^(created_at|title|published_date)$"),
    order: str = Query("desc", pattern="^(asc|desc)$")
):
    """Public: Get books with advanced filtering, sorting, and hidden pagination."""
    query = db.query(Book)

    # 1. Searching & Filtering
    if search:
        # ilike is case-insensitive search in PostgreSQL
        query = query.filter(Book.title.ilike(f"%{search}%"))
    if genre_id:
        # SQLAlchemy magic to filter Many-to-Many relationships!
        query = query.filter(Book.genres.any(id=genre_id))

    # 2. Total Count Header (Frontend uses this to calculate total pages)
    total_count = query.count()
    response.headers["X-Total-Count"] = str(total_count)

    # 3. Sorting
    sort_column = getattr(Book, sort_by)
    if order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    # 4. Pagination
    books = query.offset(skip).limit(limit).all()
    return books


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Public: Get a specific book by ID."""
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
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