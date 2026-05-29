# Mini Blog Flask Backend

A scalable Flask backend for a mini blog system using Flask, MySQL, SQLAlchemy, Flask-Migrate, JWT authentication, refresh-token cookies, blueprint routing, and a service-layer architecture.

## Features

- User registration, login, profile update, refresh, and logout
- JWT access tokens for protected APIs
- HttpOnly refresh-token cookie with database-backed revocation
- Blog CRUD with owner-or-admin authorization
- Comment creation and delete authorization for comment owner, blog owner, or admin
- Flask-Migrate support for schema evolution
- Consistent JSON responses with `success`, `message`, and `data`

## Project Structure

```bash
app/
  __init__.py
  config.py
  extensions.py
  models/
  routes/
  services/
  schemas/
  utils/
  errors/
migrations/
tests/
.env.example
requirements.txt
run.py
```

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy environment settings:

```bash
cp .env.example .env
```

4. Update `DATABASE_URI` in `.env` to point to your MySQL database.

5. Initialize migrations on a fresh clone:

```bash
flask --app run.py db init
flask --app run.py db migrate -m "initial schema"
flask --app run.py db upgrade
```

If the `migrations/` directory already exists, skip `db init` and run only migrate/upgrade.

6. Start the server:

```bash
python run.py
```

The API will be available at `http://127.0.0.1:5000`.

## Environment Variables

| Variable | Description |
| --- | --- |
| `DATABASE_URI` | SQLAlchemy connection string, intended for MySQL via PyMySQL |
| `JWT_SECRET_KEY` | Secret used to sign JWT tokens |
| `JWT_ACCESS_TOKEN_EXPIRES_MINUTES` | Access token lifetime in minutes |
| `JWT_REFRESH_TOKEN_EXPIRES_DAYS` | Refresh token lifetime in days |
| `JWT_REFRESH_COOKIE_NAME` | Refresh token cookie name |
| `JWT_REFRESH_COOKIE_PATH` | Cookie path, defaults to `/api/auth` |
| `JWT_REFRESH_COOKIE_SECURE` | Use `true` in HTTPS environments |
| `JWT_COOKIE_CSRF_PROTECT` | Enable CSRF protection if your client supports it |
| `JWT_COOKIE_SAMESITE` | Cookie SameSite policy |

## API Endpoints

### Auth

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `POST /api/auth/logout`

Register request:

```json
{
  "email": "user@example.com",
  "password": "Password123!",
  "user_name": "writer"
}
```

Login request:

```json
{
  "email": "user@example.com",
  "password": "Password123!"
}
```

### Users

- `GET /api/users/me`
- `PUT /api/users/me`

Profile update request:

```json
{
  "user_name": "writer-updated",
  "description": "Flask mini blog author",
  "avt_img": "https://example.com/avatar.png"
}
```

### Blogs

- `POST /api/blogs`
- `GET /api/blogs`
- `GET /api/blogs/<blog_id>`
- `PUT /api/blogs/<blog_id>`
- `DELETE /api/blogs/<blog_id>`

Create blog request:

```json
{
  "title": "My first blog",
  "content": "This is my first post."
}
```

### Comments

- `POST /api/blogs/<blog_id>/comments`
- `DELETE /api/comments/<comment_id>`

Create comment request:

```json
{
  "content": "Great post!"
}
```

## Example cURL Flow

Register:

```bash
curl -X POST http://127.0.0.1:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"Password123!","user_name":"writer"}'
```

Login and store cookies:

```bash
curl -X POST http://127.0.0.1:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{"email":"user@example.com","password":"Password123!"}'
```

Use the returned `access_token` in protected requests:

```bash
curl -X POST http://127.0.0.1:5000/api/blogs \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -d '{"title":"My first blog","content":"This is my first post."}'
```

Refresh the access token from the HttpOnly cookie:

```bash
curl -X POST http://127.0.0.1:5000/api/auth/refresh \
  -b cookies.txt \
  -c cookies.txt
```

Logout and revoke the refresh token:

```bash
curl -X POST http://127.0.0.1:5000/api/auth/logout \
  -b cookies.txt \
  -c cookies.txt
```

## Postman Testing Flow

1. Register a user.
2. Login and copy the `access_token` from the JSON response.
3. Let Postman capture the `refresh_token` HttpOnly cookie automatically.
4. Add `Authorization: Bearer <access_token>` for protected user/blog/comment routes.
5. Call `POST /api/auth/refresh` to get a new access token while reusing the stored cookie.
6. Call `POST /api/auth/logout` to revoke the stored refresh token and clear the cookie.

## Notes

- Passwords are hashed with Werkzeug and never returned in responses.
- Refresh tokens are stored in the database and revoked on logout or rotation.
- Blog detail responses include nested comments.
- The default test configuration uses SQLite for fast local verification, while production usage is intended for MySQL.
# codex-miniblog-be
