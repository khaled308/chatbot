# Chatbot frontend

React + TypeScript (Vite) client for the FastAPI chatbot API. The layout follows
the "Quiet" reference: white column on a light canvas, sidebar with the chat list,
one conversation column, a pill composer.

## Run it

```bash
# terminal 1, from the repo root: the API on :8000
uvicorn main:app --reload --app-dir src

# terminal 2, from this folder
npm install
npm run dev          # http://localhost:3000
```

The API allows `http://localhost:3000` and `http://127.0.0.1:5173` through CORS.
To point at another API, copy `.env.example` to `.env` and set `VITE_API_URL`.

Sign in with an account from the API (`src/seed.py` creates
`khaled@example.com` / `user12345`).

## What it talks to

| Screen | Endpoint |
| --- | --- |
| Sign in | `POST /auth/login`, `GET /auth/me`, `POST /auth/refresh` |
| Sidebar | `GET /conversations?sorted_by=updated_at` (title, `updated_at`, `preview`) |
| Thread | `GET /conversations/{id}/messages`, `GET /conversations/{id}/tags` |
| Send | `POST /chat` with SSE events `meta`, `token`, `done`, `error` |
| Header | `GET /chat/model` |
| Delete | `DELETE /conversations/{id}` |

Access tokens are short lived, so every request goes through a wrapper that
refreshes once on a 401 and retries. The stream is read with `fetch` +
`ReadableStream` because `EventSource` cannot POST.

## Layout notes

- Desktop: sidebar 284px, thread column 700px, composer pinned to the bottom.
- Under 860px the sidebar becomes the conversations screen, and a drawer inside a
  conversation; the header shows the chat title instead of the model name.
- The "+" and microphone buttons are disabled on purpose: the API accepts an
  `attachment` field but nothing stores or sends attachments yet.
