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

class UpdateUsernameRequest(BaseModel):
    new_username: str = Field(..., min_length=3, max_length=50)

class UpdatePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6)

class RoleUpdateRequest(BaseModel):
    role: str = Field(..., pattern="^(user|staff)$")

# -----------------
# GENRE SCHEMAS
# -----------------
class GenreRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class GenreResponse(GenreRequest):
    id: int
    model_config = ConfigDict(from_attributes=True)


# -----------------
# AUTHOR SCHEMAS
# -----------------
class AuthorRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    bio: str = Field(..., min_length=10) # Made required
    dob: date # Made required


class AuthorResponse(AuthorRequest):
    id: int
    model_config = ConfigDict(from_attributes=True)


# -----------------
# BOOK SCHEMAS
# -----------------
class BookRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10) # Made required
    pages: int = Field(..., ge=1) # Made required
    published_date: date # Made required
    cover_image: str # Made required
    author_ids: List[int] = Field(..., min_length=1)
    genre_ids: List[int] = Field(..., min_length=1)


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