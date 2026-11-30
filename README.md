# Focus / Flow — Pomodoro Task Workspace

[![API and frontend validation](https://github.com/nlmehmet/pomodoro-ai-pratik/actions/workflows/validation.yml/badge.svg?branch=main)](https://github.com/nlmehmet/pomodoro-ai-pratik/actions/workflows/validation.yml)

[Verified development CI](https://github.com/nlmehmet/pomodoro-ai-pratik/actions/runs/46371390697) · Current main status is shown by the badge.

A small React/Vite and FastAPI learning project combining a 25-minute focus timer and a task list. The engineering-foundation changes persist tasks and their completion status in SQLite, validate task titles, and connect the UI to the completion API.

## Architecture

```mermaid
flowchart LR
    UI["React / Vite timer and tasks"] --> API["FastAPI task endpoints"]
    API --> DB["Local SQLite"]
    DB --> API
    API --> UI
```

The current API rejects unknown request fields and out-of-range SQLite task identifiers. [Isolated regression evidence](https://github.com/nlmehmet/agent-control/actions/runs/46446637263) was recorded before merging; the public CI checks backend and frontend separately.

## Local development

Backend (Python 3.10+):

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Frontend in a separate terminal (use a Node.js release compatible with the Vite dependencies):

```sh
cd frontend
npm ci
npm run dev
```

Default API: http://127.0.0.1:8000. For local development, `VITE_API_URL` can override the frontend endpoint. The API binds to localhost and allows the two local Vite origins.

## API and validation

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /tasks | List tasks |
| POST | /tasks | Create a task with a nonblank title of at most 200 characters |
| PATCH | /tasks/{id} | Set completed to a JSON boolean |

The SQLite file is local and ignored by Git. Set `POMODORO_DB` to a different file path if needed; back up the database before migration or deletion.

```sh
cd backend
python -m pip install httpx
python -m unittest -v
# From frontend/:
npm run lint
npm run build
```

## Limitations

Single-user local prototype, no authentication or production deployment support. Timer state is not persisted; no AI integration is implemented. Automated backend tests and frontend build/lint are not equivalent to end-to-end browser validation.
