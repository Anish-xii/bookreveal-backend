# app/db/seed.py
import os
from dotenv import load_dotenv
from datetime import datetime

from app.db.database import SessionLocal, engine
from app.db.database import Base  # Import Base to drop/create tables
from app.db.models import Book, Author, Genre, User, UserRole
from app.core.security import get_password_hash

load_dotenv()


def seed_database():
    print("Dropping all existing tables...")
    Base.metadata.drop_all(bind=engine)

    print("Recreating clean tables...")
    Base.metadata.create_all(bind=engine)

    print("Starting database seed...")
    db = SessionLocal()

    try:
        # ---------------------------------------------------------
        # 1. SEED GENRES
        # ---------------------------------------------------------
        print("Injecting Genres...")
        genres_data = [
            'Self-Help', 'Business', 'Finance', 'Philosophy', 'Psychology',
            'History', 'Fantasy', 'Magic', 'Light Novel', 'Isekai',
            'Horror', 'Thriller', 'Classic', 'Adventure', 'Anthropology',
            'Behavioral economics', 'Cognitive science', 'Fiction', 'Investing',
            'Nonfiction', 'Personal development', 'Productivity', 'Social science',
            'Strategy', 'Suspense', '1-example-g', '2-example-g', '3-example-g'
        ]

        db_genres = {}
        for name in genres_data:
            genre = Genre(name=name)
            db.add(genre)
            db_genres[name] = genre  # Store in a dict so we can easily link them later

        db.flush()  # Save genres to DB to get their IDs

        # ---------------------------------------------------------
        # 2. SEED AUTHORS & BOOKS (Paste your JS objects here!)
        # ---------------------------------------------------------
        print("Injecting Books and Authors...")

        # NOTE: I have translated the JS object structure to Python dictionaries.
        # If you have more books in your original JS file, you can copy-paste
        # them directly into this list using this exact same format!
        books_data = [
            {
                "title": "Clean Code",
                "description": "A Handbook of Agile Software Craftsmanship.",
                "pages": 464,
                "publishedDate": "2008-08-01",
                "coverImage": "https://example.com/cleancode.jpg",
                "authors": ["Robert C. Martin"],
                "genres": ["Programming", "Education"]
            },
            {
                "title": "The Pragmatic Programmer",
                "description": "Your journey to mastery.",
                "pages": 352,
                "publishedDate": "2019-09-13",
                "coverImage": "https://example.com/pragmatic.jpg",
                "authors": ["David Thomas", "Andrew Hunt"],
                "genres": ["Programming", "Education"]
            }
            # ... Paste the rest of your JS book array here!
        ]

        for b_data in books_data:
            # 1. Handle Authors
            db_authors = []
            for author_name in b_data["authors"]:
                # Check if author exists so we don't duplicate them
                author = db.query(Author).filter(Author.name == author_name).first()
                if not author:
                    author = Author(name=author_name)
                    db.add(author)
                    db.flush()
                db_authors.append(author)

            # 2. Handle Genres
            book_genres = []
            for genre_name in b_data["genres"]:
                # Fetch genre from our previously saved dictionary, or create if missing
                genre = db_genres.get(genre_name)
                if not genre:
                    genre = Genre(name=genre_name)
                    db.add(genre)
                    db.flush()
                    db_genres[genre_name] = genre
                book_genres.append(genre)

            # 3. Create Book
            # Convert string date to Python date object
            pub_date = datetime.strptime(b_data["publishedDate"], "%Y-%m-%d").date() if b_data.get(
                "publishedDate") else None

            new_book = Book(
                title=b_data["title"],
                description=b_data.get("description"),
                pages=b_data.get("pages"),
                published_date=pub_date,
                cover_image=b_data.get("coverImage")
            )

            # 4. Link relationships directly (SQLAlchemy magic replacing the JS loop)
            new_book.authors.extend(db_authors)
            new_book.genres.extend(book_genres)

            db.add(new_book)

        # ---------------------------------------------------------
        # 3. SEED USERS & STAFF
        # ---------------------------------------------------------
        print("Injecting Users and Staff...")

        default_password = os.getenv("DEFAULT_PASSWORD")
        if not default_password:
            raise ValueError("DEFAULT_PASSWORD is not set in .env")

        hashed_password = get_password_hash(default_password)

        users_to_seed = [
            # 3 Normal Users
            {"username": "testuser1", "email": "user1@test.com", "role": UserRole.user},
            {"username": "testuser2", "email": "user2@test.com", "role": UserRole.user},
            {"username": "testuser3", "email": "user3@test.com", "role": UserRole.user},
            # 2 Staff Accounts
            {"username": "teststaff1", "email": "staff1@test.com", "role": UserRole.staff},
            {"username": "teststaff2", "email": "staff2@test.com", "role": UserRole.staff},
            # Admin Account
            {"username": "admin", "email": "admin@test.com", "role": UserRole.admin}
        ]

        for u in users_to_seed:
            new_user = User(
                username=u["username"],
                email=u["email"],
                password=hashed_password,
                role=u["role"]
            )
            db.add(new_user)

        # ---------------------------------------------------------
        # 4. COMMIT EVERYTHING
        # ---------------------------------------------------------
        db.commit()
        print("✅ All tables dropped, recreated, and successfully seeded!")

    except Exception as e:
        db.rollback()
        print(f"❌ Seeding failed: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()