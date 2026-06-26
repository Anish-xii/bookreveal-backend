# app/tests/test_api.py
import pytest


# 1. DEFAULT & AUTH TESTS

def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200


def test_register_and_login(client):
    # Test Register
    res = client.post("/api/auth/register", json={
        "username": "newuser", "email": "new@test.com", "password": "password123"
    })
    assert res.status_code == 201

    # Test Duplicate Email Block
    res_dup = client.post("/api/auth/register", json={
        "username": "newuser2", "email": "new@test.com", "password": "password123"
    })
    assert res_dup.status_code == 400

    # Test Login
    res_login = client.post("/api/auth/login", data={
        "username": "new@test.com", "password": "password123"
    })
    assert res_login.status_code == 200
    assert "access_token" in res_login.json()


# 2. RBAC (ROLE-BASED ACCESS CONTROL) TESTS

def test_normal_user_cannot_create_author(client, normal_user_token):
    headers, _ = normal_user_token
    res = client.post("/api/authors/", json={
        "name": "Test", "bio": "Test bio text", "dob": "1990-01-01"
    }, headers=headers)
    assert res.status_code == 403  # Forbidden!


def test_staff_can_create_author(client, staff_token):
    headers, _ = staff_token
    res = client.post("/api/authors/", json={
        "name": "Staff Author", "bio": "A valid length bio string", "dob": "1990-01-01"
    }, headers=headers)
    assert res.status_code == 201


# 3. CORE CRUD & SAFEGUARDS (Books, Authors, Genres)

def test_create_book(client, staff_token, seed_data):
    headers, _ = staff_token
    res = client.post("/api/books/", json={
        "title": "Dune Messiah", "description": "The sequel to Dune",
        "pages": 256, "published_date": "1969-01-01", "cover_image": "url",
        "author_ids": [seed_data["author_id"]], "genre_ids": [seed_data["genre_id"]]
    }, headers=headers)
    assert res.status_code == 201
    assert res.json()["title"] == "Dune Messiah"


def test_delete_author_safeguard(client, admin_token, seed_data):
    """Test that we CANNOT delete an author if they are linked to a book!"""
    headers, _ = admin_token
    res = client.delete(f"/api/authors/{seed_data['author_id']}", headers=headers)
    assert res.status_code == 400
    assert "linked to existing books" in res.json()["detail"]


# 4. REVIEW & COMMUNITY TESTS

def test_create_and_update_review(client, normal_user_token, seed_data):
    headers, user = normal_user_token

    # 1. Create Review
    res = client.post("/api/reviews/", json={
        "book_id": seed_data["book_id"], "content": "Amazing book!", "rating": 5
    }, headers=headers)
    assert res.status_code == 201
    review_id = res.json()["id"]

    # 2. Update Own Review
    res_update = client.put(f"/api/reviews/{review_id}", json={
        "content": "Actually, it's 4 stars.", "rating": 4
    }, headers=headers)
    assert res_update.status_code == 200
    assert res_update.json()["rating"] == 4


def test_like_review(client, normal_user_token, staff_token, seed_data):
    user_headers, _ = normal_user_token
    staff_headers, _ = staff_token

    # User creates a review
    res = client.post("/api/reviews/", json={
        "book_id": seed_data["book_id"], "content": "Good!", "rating": 5
    }, headers=user_headers)
    review_id = res.json()["id"]

    # Staff likes the user's review
    like_res = client.post(f"/api/reviews/{review_id}/like", headers=staff_headers)
    assert like_res.status_code == 200
    assert like_res.json()["message"] == "Review liked successfully"


# 5. USER PROFILE & MY BOOKS

def test_my_books_collection(client, normal_user_token, seed_data):
    headers, _ = normal_user_token

    # Add to collection
    add_res = client.post(f"/api/user/mybooks/{seed_data['book_id']}", headers=headers)
    assert add_res.status_code == 200

    # View collection
    get_res = client.get("/api/user/mybooks", headers=headers)
    assert len(get_res.json()) == 1

    # Remove from collection
    del_res = client.delete(f"/api/user/mybooks/{seed_data['book_id']}", headers=headers)
    assert del_res.status_code == 200


# 6. ADMIN & STAFF CONTROLS

def test_admin_can_promote_user(client, admin_token, normal_user_token):
    admin_headers, _ = admin_token
    _, target_user = normal_user_token  # Get the ID of the normal user

    # Admin promotes normal user to staff
    res = client.patch(f"/api/admin/users/{target_user.id}/role", json={
        "role": "staff"
    }, headers=admin_headers)

    assert res.status_code == 200
    assert "staff" in res.json()["message"]


def test_staff_cannot_block_admin(client, staff_token, admin_token):
    staff_headers, _ = staff_token
    _, admin_user = admin_token

    # Staff tries to block Admin (Should fail)
    res = client.patch(f"/api/admin/users/{admin_user.id}/block", headers=staff_headers)
    assert res.status_code == 403