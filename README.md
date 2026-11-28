# Task Tracker

React frontend + FastAPI backend + PostgreSQL, run as three Docker Compose services.

## Run

```bash
docker compose down -v      # only needed once if you ran an older version (resets the database)
docker compose up --build
```

- App: http://localhost:3000 (log in with `alice` / `password123`, or sign up)
- API docs (Swagger): http://localhost:8000/docs

## Data model 

```text
User 1──1 Profile
User 1──* Task *──* Tag      (many-to-many through the task_tags table)
```

Seed data created on first start: 10 users, 10 profiles, 20 tasks, 10 tags, 40 task–tag links.

## API (all under /api/v1)

All `GET` requests are public. `POST`, `PUT`, `PATCH`, `DELETE` need `Authorization: Bearer <token>` (get one from `POST /auth/login`).

| Resource | Endpoints |
| --- | --- |
| Auth | `POST /auth/signup`, `POST /auth/login` |
| Users | `GET /users`, `GET /users/{id}`, `GET /users/me`, `PATCH /users/me` (username), `PUT /users/me/password`, `DELETE /users/me` |
| Profiles | `GET /profiles`, `GET /profiles/{id}`, `POST /profiles/me`, `PUT /profiles/me`, `DELETE /profiles/me` |
| Tasks | `GET /tasks`, `GET /tasks/{id}`, `GET /tasks/mine` (login required), `POST`, `PUT`, `PATCH`, `DELETE /tasks/{id}` |
| Tags | `GET /tags`, `GET /tags/{id}`, `POST /tags`, `PUT /tags/{id}`, `DELETE /tags/{id}` |

## Frontend pages

- `/login`, `/signup` — public
- `/tasks` — protected: create, list, rename, change status and delete your tasks, with tags
- `/profile` — protected: shows your user info, update username, change password
