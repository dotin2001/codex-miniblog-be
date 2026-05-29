from app.extensions import db


def register_user(client, **overrides):
    payload = {
        "email": "user@example.com",
        "password": "Password123!",
        "user_name": "writer",
    }
    payload.update(overrides)
    return client.post("/api/auth/register", json=payload)


def login_user(client, email="user@example.com", password="Password123!"):
    return client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )


def auth_headers(access_token):
    return {"Authorization": f"Bearer {access_token}"}


def test_auth_flow_hides_password_and_rotates_refresh_cookie(client, app_ctx, models):
    register_response = register_user(client)

    assert register_response.status_code == 201
    assert register_response.get_json()["data"]["user"]["email"] == "user@example.com"
    assert "password" not in register_response.get_json()["data"]["user"]

    login_response = login_user(client)
    login_body = login_response.get_json()

    assert login_response.status_code == 200
    assert login_body["data"]["access_token"]
    assert "refresh_token=" in login_response.headers["Set-Cookie"]
    assert "password" not in login_body["data"]["user"]

    with app_ctx.app_context():
        stored_tokens = models["RefreshToken"].query.all()
        assert len(stored_tokens) == 1
        assert stored_tokens[0].is_revoke is False
        original_jti = stored_tokens[0].jti

    refresh_response = client.post("/api/auth/refresh")
    refresh_body = refresh_response.get_json()

    assert refresh_response.status_code == 200
    assert refresh_body["data"]["access_token"]
    assert "refresh_token=" in refresh_response.headers["Set-Cookie"]

    with app_ctx.app_context():
        rotated_token = models["RefreshToken"].query.filter_by(jti=original_jti).first()
        assert rotated_token.is_revoke is True
        assert models["RefreshToken"].query.filter_by(is_revoke=False).count() == 1

    logout_response = client.post("/api/auth/logout")

    assert logout_response.status_code == 200
    assert "refresh_token=;" in logout_response.headers["Set-Cookie"]

    with app_ctx.app_context():
        assert models["RefreshToken"].query.filter_by(is_revoke=False).count() == 0


def test_protected_profile_requires_access_token(client):
    response = client.put("/api/users/me", json={"description": "new bio"})

    assert response.status_code == 401
    assert response.get_json()["success"] is False


def test_blog_detail_includes_comments(client):
    register_user(client)
    owner_token = login_user(client).get_json()["data"]["access_token"]

    blog_response = client.post(
        "/api/blogs",
        json={"title": "Nested Post", "content": "Main content"},
        headers=auth_headers(owner_token),
    )
    blog_id = blog_response.get_json()["data"]["blog"]["id"]

    client.post(
        f"/api/blogs/{blog_id}/comments",
        json={"content": "First comment"},
        headers=auth_headers(owner_token),
    )

    detail_response = client.get(f"/api/blogs/{blog_id}")
    blog_data = detail_response.get_json()["data"]["blog"]

    assert detail_response.status_code == 200
    assert len(blog_data["comments"]) == 1
    assert blog_data["comments"][0]["content"] == "First comment"


def test_blog_update_delete_requires_owner_or_admin(client, app_ctx, models):
    register_user(client)
    owner_login = login_user(client)
    owner_token = owner_login.get_json()["data"]["access_token"]

    blog_response = client.post(
        "/api/blogs",
        json={"title": "First Post", "content": "Body"},
        headers=auth_headers(owner_token),
    )
    blog_id = blog_response.get_json()["data"]["blog"]["id"]

    register_user(
        client,
        email="other@example.com",
        user_name="other",
        password="Password123!",
    )
    other_login = login_user(client, email="other@example.com")
    other_token = other_login.get_json()["data"]["access_token"]

    forbidden_update = client.put(
        f"/api/blogs/{blog_id}",
        json={"title": "Hijacked", "content": "Still body"},
        headers=auth_headers(other_token),
    )

    assert forbidden_update.status_code == 403

    with app_ctx.app_context():
        admin = models["User"].query.filter_by(email="other@example.com").first()
        admin.role = "admin"
        db.session.commit()

    admin_login = login_user(client, email="other@example.com")
    admin_token = admin_login.get_json()["data"]["access_token"]

    allowed_delete = client.delete(
        f"/api/blogs/{blog_id}",
        headers=auth_headers(admin_token),
    )

    assert allowed_delete.status_code == 200

    with app_ctx.app_context():
        assert db.session.get(models["Blog"], blog_id) is None


def test_comment_delete_allows_comment_owner_blog_owner_or_admin(client, app_ctx, models):
    register_user(client)
    owner_token = login_user(client).get_json()["data"]["access_token"]

    blog_response = client.post(
        "/api/blogs",
        json={"title": "Post", "content": "Blog body"},
        headers=auth_headers(owner_token),
    )
    blog_id = blog_response.get_json()["data"]["blog"]["id"]

    register_user(
        client,
        email="commenter@example.com",
        user_name="commenter",
        password="Password123!",
    )
    commenter_token = login_user(client, email="commenter@example.com").get_json()["data"][
        "access_token"
    ]

    comment_response = client.post(
        f"/api/blogs/{blog_id}/comments",
        json={"content": "Nice post"},
        headers=auth_headers(commenter_token),
    )
    comment_id = comment_response.get_json()["data"]["comment"]["id"]

    register_user(
        client,
        email="outsider@example.com",
        user_name="outsider",
        password="Password123!",
    )
    outsider_token = login_user(client, email="outsider@example.com").get_json()["data"][
        "access_token"
    ]

    forbidden_delete = client.delete(
        f"/api/comments/{comment_id}",
        headers=auth_headers(outsider_token),
    )

    assert forbidden_delete.status_code == 403

    allowed_delete = client.delete(
        f"/api/comments/{comment_id}",
        headers=auth_headers(owner_token),
    )

    assert allowed_delete.status_code == 200

    with app_ctx.app_context():
        assert db.session.get(models["Comment"], comment_id) is None
