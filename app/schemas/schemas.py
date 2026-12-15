from pydantic import BaseModel, EmailStr, Field, ConfigDict, computed_field, field_validator
from typing import Optional, List
from datetime import date, datetime


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserSummary(BaseModel):
    id: int
    username: str
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str
    token: Optional[str] = None
    user: Optional[dict] = None


class UpdateUsernameRequest(BaseModel):
    new_username: str = Field(..., min_length=3, max_length=50)


class UpdatePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6)


class RoleUpdateRequest(BaseModel):
    role: str = Field(..., pattern="^(user|staff)$")


class GenreRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class GenreResponse(GenreRequest):
    id: int
    model_config = ConfigDict(from_attributes=True)


class AuthorRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    bio: Optional[str] = ""
    dob: Optional[date] = None


class AuthorResponse(BaseModel):
    id: int
    name: str
    bio: Optional[str] = None
    dob: Optional[date] = None
    model_config = ConfigDict(from_attributes=True)


class BookRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    pages: int = Field(..., ge=1)
    published_date: date = Field(..., validation_alias="publishedDate")
    cover_image: str = Field(..., validation_alias="coverImage")
    author_ids: List[int] = Field(..., min_length=1, validation_alias="authorIds")
    genre_ids: List[int] = Field(..., min_length=1, validation_alias="genreIds")

    model_config = ConfigDict(populate_by_name=True)


class BookResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    pages: Optional[int] = None
    published_date: Optional[date] = Field(None, serialization_alias="publishedDate")
    cover_image: Optional[str] = Field(None, serialization_alias="coverImage")
    authors: List[AuthorResponse] = Field(default=[], serialization_alias="Authors")
    genres: List[GenreResponse] = Field(default=[], serialization_alias="Genres")
    averageRating: float = 0.0

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ReviewCreateRequest(BaseModel):
    book_id: int = Field(..., ge=1, validation_alias="bookId")
    content: Optional[str] = None
    rating: Optional[int] = Field(None, ge=0, le=5)
    parent_id: Optional[int] = Field(None, validation_alias="parentId")

    model_config = ConfigDict(populate_by_name=True)


class ReviewUpdateRequest(BaseModel):
    content: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)


class ReplyResponse(BaseModel):
    id: int
    content: Optional[str] = None
    created_at: datetime = Field(..., serialization_alias="createdAt")
    user: Optional[UserSummary] = Field(None, serialization_alias="User")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class ReviewResponse(BaseModel):
    id: int
    content: Optional[str] = None
    rating: Optional[int] = None
    parent_id: Optional[int] = None
    user_id: int
    book_id: int
    created_at: datetime = Field(..., serialization_alias="createdAt")
    user: Optional[UserSummary] = Field(None, serialization_alias="User")
    replies: List[ReplyResponse] = Field(default=[], serialization_alias="Replies")
    likesCount: int = 0

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    @field_validator("replies", mode="before")
    @classmethod
    def coerce_none_replies(cls, v):
        return [] if v is None else v