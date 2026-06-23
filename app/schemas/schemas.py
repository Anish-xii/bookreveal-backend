from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from datetime import date, datetime


# -----------------
# AUTH SCHEMAS
# -----------------
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class Token(BaseModel):
    access_token: str
    token_type: str


# -----------------
# GENRE SCHEMAS
# -----------------
class GenreRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class GenreResponse(GenreRequest):
    id: int
    model_config = ConfigDict(from_attributes=True)  # Tells Pydantic to read SQLAlchemy objects


# -----------------
# AUTHOR SCHEMAS
# -----------------
class AuthorRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    bio: Optional[str] = None
    dob: Optional[date] = None


class AuthorResponse(AuthorRequest):
    id: int
    model_config = ConfigDict(from_attributes=True)


# -----------------
# BOOK SCHEMAS
# -----------------
class BookRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    pages: Optional[int] = Field(None, ge=1)
    published_date: Optional[date] = None
    cover_image: Optional[str] = None
    author_ids: List[int] = []
    genre_ids: List[int] = []


class BookResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    pages: Optional[int]
    published_date: Optional[date]
    cover_image: Optional[str]
    authors: List[AuthorResponse] = []
    genres: List[GenreResponse] = []

    model_config = ConfigDict(from_attributes=True)


# -----------------
# REVIEW SCHEMAS
# -----------------
class ReviewCreateRequest(BaseModel):
    book_id: int = Field(..., ge=1)
    content: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    parent_id: Optional[int] = None


class ReviewUpdateRequest(BaseModel):
    content: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)


class ReviewResponse(BaseModel):
    id: int
    content: Optional[str]
    rating: Optional[int]
    parent_id: Optional[int]
    user_id: int
    book_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)