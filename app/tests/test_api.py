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
    assert "Email already" in res_dup.json()["detail"]

    # Test Invalid Password Block
    res_bad_pw = client.post("/api/auth/login", json={
        "email": "new@test.com", "password": "wrongpassword"
    })
    assert res_bad_pw.status_code == 400
    assert res_bad_pw.json()["detail"] == "Invalid email or password"

    # Test Login (JSON payload)
    res_login = client.post("/api/auth/login", json={
        "email": "new@test.com", "password": "password123"
    })
    assert res_login.status_code == 200
    assert "access_token" in res_login.json()


# 2. RBAC (ROLE-BASED ACCESS CONTROL) TESTS

def test_normal_user_cannot_create_author(client, normal_user_token):
    headers, _ = normal_user_token
    res = client.post("/api/authors", json={
        "name": "Test", "bio": "Test bio text", "dob": "1990-01-01"
    }, headers=headers)
    assert res.status_code == 403


def test_staff_can_create_author(client, staff_token):
    headers, _ = staff_token
    res = client.post("/api/authors", json={
        "name": "Staff Author", "bio": "A valid length bio string", "dob": "1990-01-01"
    }, headers=headers)
    assert res.status_code == 201


# 3. CORE CRUD & SAFEGUARDS (Books, Authors, Genres)

def test_create_book(client, staff_token, seed_data):
    headers, _ = staff_token
    res = client.post("/api/books", json={
        "title": "Dune Messiah",
        "description": "The sequel to Dune",
        "pages": 256,
        "publishedDate": "1969-01-01",
        "coverImage": "https://example.com/dune-messiah.jpg",
        "authorIds": [seed_data["author_id"]],
        "genreIds": [seed_data["genre_id"]],
    }, headers=headers)
    assert res.status_code == 201
    assert "bookId" in res.json()


def test_delete_author_safeguard(client, admin_token, seed_data):
    """Cannot delete an author linked to an existing book."""
    headers, _ = admin_token
    res = client.delete(f"/api/authors/{seed_data['author_id']}", headers=headers)
    assert res.status_code == 400
    assert "linked to existing books" in res.json()["detail"]


def test_delete_genre_safeguard(client, staff_token, seed_data):
    """Cannot delete a genre linked to an existing book."""
    headers, _ = staff_token
    res = client.delete(f"/api/genres/{seed_data['genre_id']}", headers=headers)
    assert res.status_code == 400
    assert "linked to existing books" in res.json()["detail"]


# 4. REVIEW, REPLY & COMMUNITY TESTS

def test_single_review_rule_and_replies(client, normal_user_token, staff_token, seed_data):
    user_headers, _ = normal_user_token
    staff_headers, _ = staff_token
    book_id = seed_data["book_id"]

    # 1. Create top-level review (with rating, optional content)
    res = client.post("/api/reviews", json={
        "bookId": book_id, "content": "Amazing book!", "rating": 5
    }, headers=user_headers)
    assert res.status_code == 201
    review_id = res.json()["id"]

    # 2. Prevent second top-level review on the same book by the same user
    res_dup = client.post("/api/reviews", json={
        "bookId": book_id, "content": "Second review attempt", "rating": 4
    }, headers=user_headers)
    assert res_dup.status_code == 400
    assert "already reviewed" in res_dup.json()["detail"].lower()

    # 3. Allow unlimited replies (both from other users and the same user)
    reply_1 = client.post("/api/reviews", json={
        "bookId": book_id, "parentId": review_id, "content": "Agreed!"
    }, headers=staff_headers)
    assert reply_1.status_code == 201

    reply_2 = client.post("/api/reviews", json={
        "bookId": book_id, "parentId": review_id, "content": "Follow-up reply!"
    }, headers=user_headers)
    assert reply_2.status_code == 201

    # 4. Fetch book reviews and verify nested Replies list serializes cleanly
    reviews_res = client.get(f"/api/books/{book_id}/reviews")
    assert reviews_res.status_code == 200
    reviews_data = reviews_res.json()
    assert len(reviews_data) == 1
    replies = reviews_data[0].get("Replies") or reviews_data[0].get("replies")
    assert len(replies) == 2

    # 5. Update Own Review
    res_update = client.put(f"/api/reviews/{review_id}", json={
        "content": "Actually, it's 4 stars.", "rating": 4
    }, headers=user_headers)
    assert res_update.status_code == 200
    assert res_update.json()["rating"] == 4


def test_like_review(client, normal_user_token, staff_token, seed_data):
    user_headers, _ = normal_user_token
    staff_headers, _ = staff_token

    res = client.post("/api/reviews", json={
        "bookId": seed_data["book_id"], "content": "Good!", "rating": 5
    }, headers=user_headers)
    assert res.status_code == 201
    review_id = res.json()["id"]

    like_res = client.post(f"/api/reviews/{review_id}/like", headers=staff_headers)
    assert like_res.status_code == 200
    assert like_res.json()["message"] in ("Liked", "Unliked")


# 5. USER PROFILE & MY BOOKS

def test_my_books_collection(client, normal_user_token, seed_data):
    headers, _ = normal_user_token

    # Add to collection
    add_res = client.post(f"/api/user/mybooks/{seed_data['book_id']}", headers=headers)
    assert add_res.status_code in (200, 201)

    # View collection
    get_res = client.get("/api/user/mybooks", headers=headers)
    assert get_res.status_code == 200
    assert len(get_res.json()) == 1

    # Remove from collection
    del_res = client.delete(f"/api/user/mybooks/{seed_data['book_id']}", headers=headers)
    assert del_res.status_code == 200


# 6. ADMIN & STAFF CONTROLS

def test_admin_can_promote_user(client, admin_token, normal_user_token):
    admin_headers, _ = admin_token
    _, target_user = normal_user_token

    res = client.patch(f"/api/admin/users/{target_user.id}/role", json={
        "role": "staff"
    }, headers=admin_headers)

    assert res.status_code == 200
    assert "staff" in res.json()["message"]


def test_admin_block_user_prevents_login(client, admin_token, normal_user_token):
    admin_headers, _ = admin_token
    _, target_user = normal_user_token

    # Admin blocks user
    block_res = client.patch(f"/api/admin/users/{target_user.id}/block", headers=admin_headers)
    assert block_res.status_code == 200

    # Blocked user cannot log in
    login_res = client.post("/api/auth/login", json={
        "email": target_user.email, "password": "password123"
    })
    assert login_res.status_code == 403
    assert "blocked" in login_res.json()["detail"].lower()


def test_staff_cannot_block_admin(client, staff_token, admin_token):
    staff_headers, _ = staff_token
    _, admin_user = admin_token

    res = client.patch(f"/api/admin/users/{admin_user.id}/block", headers=staff_headers)
    assert res.status_code == 403