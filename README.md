# Chatbot

A chat application built around a FastAPI backend and a React frontend.

The backend handles accounts, conversations, messages and tags in Postgres, and
streams answers from an LLM provider over Server-Sent Events. The frontend is a
single-page client for the same API: sign in, browse your conversations, open
one, and watch the reply arrive token by token.

Everything runs locally with one Postgres container. There are no external
services besides the model provider.

## Stack

| Layer | What I used |
| --- | --- |
| API | FastAPI, Pydantic v2 |
| Database | PostgreSQL, SQLAlchemy 2 (typed models), Alembic |
| Auth | JWT access and refresh tokens (PyJWT), argon2 password hashing (pwdlib) |
| Model | OpenAI-compatible Chat Completions API, streamed with the `openai` async client |
| Frontend | React 19, TypeScript, Vite 8 |

## Requirements

- Python 3.11 or newer. The pinned `fastapi`, `SQLAlchemy`, `uvicorn` and
  `pydantic-settings` releases all require 3.11+.
- Docker, for the Postgres container. If you already run Postgres somewhere
  else, skip Docker and point `DATABASE_URL` at your server.
- Node 20.19+ or 22.12+, which is what Vite 8 needs.

## Run it locally

### 1. Install the backend

```bash
git clone https://github.com/khaled308/chatbot.git
cd chatbot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` is a freeze of the environment I developed in, so it pins
more than the application itself needs. The first install takes a while.

### 2. Start Postgres

```bash
docker compose up -d db
docker compose ps          # db should report healthy
```

The container publishes port 5433 on the host (5432 inside), so it will not
collide with a Postgres you already have running on the default port.

### 3. Create the `.env` file

```bash
cp .env.example .env
```

Fill it in. This is a working local setup:

```dotenv
POSTGRES_USER=chatbot
POSTGRES_PASSWORD=chatbot
POSTGRES_DB=chatbot
DATABASE_URL=postgresql+psycopg://chatbot:chatbot@localhost:5433/chatbot
JWT_SECRET=replace-me-with-a-long-random-string
LLM_API_KEY=your-provider-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

Generate the JWT secret with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Every variable, and who reads it:

| Variable | Read by | Notes |
| --- | --- | --- |
| `POSTGRES_USER` | `docker-compose.yaml` | User created inside the container. |
| `POSTGRES_PASSWORD` | `docker-compose.yaml` | Compose refuses to start without it. |
| `POSTGRES_DB` | `docker-compose.yaml` | Database created inside the container. |
| `DATABASE_URL` | SQLAlchemy, Alembic | Must point at port 5433 for the container above. Keep the `+psycopg` driver: `psycopg` 3 is what `requirements.txt` installs. |
| `JWT_SECRET` | `src/core/security.py` | HS256 key for access tokens. Use a long random value. |
| `LLM_API_KEY` | `src/llm/client.py` | Key for the provider. |
| `LLM_BASE_URL` | `src/llm/client.py` | Any OpenAI-compatible endpoint, for example `https://api.openai.com/v1`. |
| `LLM_MODEL` | `src/llm/client.py`, `GET /chat/model` | Model name sent with every request and shown in the frontend header. |

The compose healthcheck runs `pg_isready -U chatbot -d chatbot`, so the
container reports healthy only when `POSTGRES_USER` and `POSTGRES_DB` are both
`chatbot`. Change those two values and you have to change the healthcheck too.

The frontend has its own `.env`, covered in step 7.

### 4. Create the schema

```bash
alembic upgrade head
```

Alembic reads the database URL from the same settings object the app uses, so
run it from the repository root with `.env` in place. `alembic.ini` adds `src/`
to the path, which is how the migrations import `core` and `models`.

To add a migration after changing a model:

```bash
alembic revision --autogenerate -m "what changed"
```

### 5. Optional: seed data

```bash
python src/seed.py
```

This creates two accounts, three tags and three conversations:

| Email | Password | Role |
| --- | --- | --- |
| `khaled@example.com` | `user12345` | user |
| `admin@example.com` | `admin12345` | admin |

It is safe to run more than once: it checks for existing rows first.

### 6. Run the API

```bash
uvicorn main:app --reload --app-dir src
```

or `make dev`, which is the same command. The API listens on
<http://localhost:8000>, the interactive docs are at
<http://localhost:8000/docs> and ReDoc at <http://localhost:8000/redoc>.

`--app-dir src` is what makes `main:app` importable, since the package layout
lives under `src/` and there is no installed package.

### 7. Run the frontend

```bash
cd frontend
cp .env.example .env      # optional, the default is http://localhost:8000
npm install
npm run dev
```

The app opens on <http://localhost:3000>. Sign in with one of the seeded
accounts, or register a new one through `POST /auth/register`.

Other frontend scripts:

```bash
npm run build     # type-check and bundle into frontend/dist
npm run preview   # serve the built bundle on port 3000
```

## Hitting the API

Register a user, then log in:

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Khaled","email":"khaled@example.com","password":"user12345"}'

TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"khaled@example.com","password":"user12345"}' \
  | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

Create a conversation, then send a message and read the stream:

```bash
curl -X POST http://localhost:8000/conversations \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Token buckets"}'

curl -N -X POST http://localhost:8000/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"What is a token bucket?","conversation_id":1}'
```

`-N` turns off curl's output buffering so the events print as they arrive.
Leave `conversation_id` out and the API creates a conversation for you, titled
with the first 30 characters of the message.

Every endpoint is listed in the table below, and the OpenAPI schema at
`/openapi.json` is the authoritative version.

## API

All paths are relative to `http://localhost:8000`. "Bearer" means the request
needs `Authorization: Bearer <access token>`.

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| POST | `/auth/register` | no | Create an account. Name 3 to 30 characters, password at least 8. |
| POST | `/auth/login` | no | Email and password, returns an access and a refresh token. |
| POST | `/auth/refresh` | no | Exchange a refresh token for a new pair. |
| POST | `/auth/logout` | no | Revoke the refresh token and invalidate existing access tokens. |
| GET | `/auth/me` | Bearer | The current user. |
| GET | `/users/me` | Bearer | Same profile through the users route. |
| PUT | `/users/me` | Bearer | Change your name. |
| PUT | `/users/me/password` | Bearer | Change your password with the current one. |
| GET | `/users/{user_id}` | Bearer, admin | Read any user. |
| GET | `/conversations` | Bearer | Your conversations, newest first, with a preview of the last message. |
| POST | `/conversations` | Bearer | Create one. Title 1 to 30 characters. |
| GET | `/conversations/{conversation_id}` | Bearer | One conversation you own. |
| PUT | `/conversations/{conversation_id}` | Bearer | Rename it. |
| DELETE | `/conversations/{conversation_id}` | Bearer | Delete it and its messages. |
| GET | `/conversations/{conversation_id}/messages` | Bearer | Messages in order, oldest first. |
| POST | `/conversations/{conversation_id}/messages` | Bearer | Append a message without calling the model. |
| GET | `/conversations/{conversation_id}/messages/{message_id}` | Bearer | One message. |
| GET | `/conversations/{conversation_id}/tags` | Bearer | Tags on the conversation. |
| POST | `/conversations/{conversation_id}/tags/{tag_id}` | Bearer | Attach a tag. |
| DELETE | `/conversations/{conversation_id}/tags/{tag_id}` | Bearer | Detach a tag. |
| GET | `/tags` | Bearer | Your tags, alphabetical. |
| POST | `/tags` | Bearer | Create a tag. Names are unique per user. |
| DELETE | `/tags/{tag_id}` | Bearer | Delete a tag. |
| POST | `/chat` | Bearer | Send a message and stream the answer. |
| GET | `/chat/model` | no | The configured model name. |
| GET | `/` | no | Welcome message. |
| GET | `/health` | no | Liveness check. |

List endpoints take `limit` (1 to 100), `page`, and `search`. Conversations
also take `sorted_by`, either `created_at` or `updated_at`.

Successful responses are the resource itself. Errors all have the same shape:

```json
{"success": false, "error": {"message": "Invalid email or password", "code": 401}}
```

Validation errors add a `details` array with the field errors.

Every response carries an `X-Process-Time` header with the time the handler
took, in seconds.

## Database schema

Six tables. Alembic owns the schema, and `alembic/versions/` is the history.

| Table | Columns | Notes |
| --- | --- | --- |
| `users` | `id`, `name`, `email`, `password_hash`, `is_active`, `role`, `token_version`, `refresh_token_hash`, `refresh_token_expires_at`, `created_at`, `updated_at` | Email is unique and indexed. `role` is the `user_role` enum (`user`, `admin`). |
| `conversations` | `id`, `user_id`, `title`, `created_at`, `updated_at` | `user_id` references `users`. `updated_at` moves forward when a message is added. |
| `messages` | `id`, `conversation_id`, `content`, `role`, `created_at` | `conversation_id` is indexed and cascades on delete. `content` is `TEXT`. `role` is the `message_role` enum (`user`, `assistant`, `system`, `tool`). |
| `tags` | `id`, `user_id`, `name` | `user_id` indexed, and `(user_id, name)` is unique. |
| `conversation_tags` | `conversation_id`, `tag_id` | Join table, composite primary key. |
| `alembic_version` | `version_num` | Alembic's bookkeeping. |

Deleting a conversation removes its messages: the foreign key cascades in the
database, and the relationship cascades in the ORM as well.

## Auth

Registration hashes the password with argon2 and stores nothing else. Login
returns two tokens:

- **Access token**: a JWT signed with HS256, valid for 15 minutes. Claims are
  `sub` (user id), `type` (`access`), `ver` (the user's `token_version`) and
  `exp`.
- **Refresh token**: 48 random bytes, URL-safe. Only its SHA-256 hash is
  stored, along with a 7 day expiry.

Protected routes read the bearer token, decode it, and reject it unless the
user exists, is active, and the token's `ver` matches the user's current
`token_version`. That last check is what makes revocation instant: bumping
`token_version` invalidates every access token already handed out.

Refresh tokens are single use. `POST /auth/refresh` clears the stored hash and
issues a new pair, so a token cannot be replayed. `POST /auth/logout` clears it
and bumps `token_version`. Changing a password does the same, which signs you
out everywhere.

The frontend keeps both tokens in `localStorage` and retries a request once
after a 401, refreshing first. If the refresh fails, it drops the session and
shows the sign-in screen.

## Streaming

`POST /chat` returns `text/event-stream` with `Cache-Control: no-cache` and
`X-Accel-Buffering: no`, so proxies in front of the app do not hold the events
back.

The work happens in two phases. Before the response starts, the API checks that
the conversation belongs to the caller (or creates one), inserts the user's
message, and builds the model context. Anything that can fail with a normal
status code fails there, so a bad conversation id returns 404 instead of a 200
with an empty body.

Then the generator streams the reply:

| Event | Data | When |
| --- | --- | --- |
| `meta` | `{"conversation_id": 1}` | First event, before the model is called. |
| `token` | `{"content": "Hello"}` | Once per chunk from the provider. |
| `done` | `{"message_id": 3, "conversation_id": 1, "content": "..."}` | The reply was saved. |
| `error` | `{"message": "The model provider rejected the API key."}` | Anything that stopped the reply. |

Provider failures are mapped to a readable message: timeout, rejected key,
rate limit, connection error and bad request each get their own text instead of
one generic error.

The reply is saved in a separate database session after the stream finishes.
Holding the request session open for the length of a generation would keep a
connection checked out, so the request session closes first and the save opens
its own. If the client disconnects halfway, the part of the reply that was
already sent is still saved.

Context for the model is the last 30 messages of the conversation, trimmed from
the oldest end to fit roughly 4000 estimated tokens at 2 characters per token,
always starting on a user message, with a system prompt in front. `system`
messages are excluded from history.

The frontend reads the stream with `fetch` and a `ReadableStream`, because
`EventSource` cannot send a POST body or an `Authorization` header.

## Tests

```bash
pytest
```

16 tests, no network and no database server. The fixtures in `tests/conftest.py`
build an in-memory SQLite database per test, override the `get_db` dependency,
and replace the model call with a fake async generator, so the suite covers
routing, auth, ownership checks, streaming events and context trimming without
touching the provider.

Run it from the repository root. The app is imported at collection time, so
settings are loaded then: the test run needs a `.env` file (or the same
variables in the environment) even though the tests never use the real
database. `pytest.ini` sets `pythonpath = src` and `testpaths = tests`.

## Project layout

```
.
├── alembic/
│   ├── env.py                  # reads DATABASE_URL from the app settings
│   └── versions/               # one file per migration
├── alembic.ini                 # adds src/ to the path for the migrations
├── docker-compose.yaml         # Postgres on host port 5433
├── Makefile                    # make dev
├── pytest.ini
├── requirements.txt
├── src/
│   ├── main.py                 # app, CORS, middleware, exception handlers
│   ├── seed.py                 # sample users, tags and conversations
│   ├── api/
│   │   ├── dependencies.py     # session, current user, admin guard
│   │   └── routes/             # auth, users, conversations, tags, chat
│   ├── core/                   # settings, engine, security, exceptions
│   ├── llm/                    # provider client, context builder, system prompt
│   ├── models/                 # SQLAlchemy models and the join table
│   ├── repositories/           # queries, one module per aggregate
│   ├── schemas/                # Pydantic request and response models
│   └── services/               # business rules on top of the repositories
├── tests/
└── frontend/
    ├── src/
    │   ├── api.ts              # fetch wrapper, token storage, refresh, SSE
    │   ├── components/         # Login, Sidebar, Thread, Composer, Markdown
    │   └── styles.css
    ├── index.html
    ├── package.json
    └── vite.config.ts          # dev and preview on port 3000
```

The backend is split by layer: routes parse and return, services hold the rules,
repositories hold the queries.

## Notes

- `src/core/database.py` creates the engine with `echo=True`, so SQL statements
  print to the console in development. Turn it off for anything else.
- The chat request schema accepts an `attachment` object, but nothing stores or
  forwards files yet. The frontend disables its attach and microphone buttons
  for that reason.
- CORS allows the frontend on port 3000 and Vite's default 5173, on both
  `localhost` and `127.0.0.1`. If you serve the frontend from another origin,
  add it in `src/main.py`.
