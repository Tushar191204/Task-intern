# SmartTask

SmartTask is a full-stack task management application built with React, TypeScript, FastAPI, MongoDB, and PostgreSQL.

## Features

- HttpOnly JWT authentication, bcrypt password hashing, CSRF checks, and rate-limited sign-in/registration
- MongoDB-backed user profiles
- MongoDB-only, PostgreSQL-only, and synchronized Both task storage
- Shared UUIDs and a MongoDB outbox for dual-database recovery
- Task CRUD, search, filtering, pagination, and ownership checks
- Responsive light/dark interface

## Prerequisites

- Node.js 20 or newer
- Python 3.12 (recommended; asyncpg and Pydantic have prebuilt wheels for it)
- Docker Desktop

## Start the full stack

From the `smarttask` directory:

```powershell
docker compose up --build
```

This starts the React frontend, FastAPI backend, MongoDB, and PostgreSQL containers together; no local database installation or `.env` copy is needed. Open the frontend at http://localhost:5173 and API docs at http://localhost:8000/docs. The Compose defaults are for local development only. Before exposing the app beyond localhost, set a unique `JWT_SECRET`, enable secure cookies behind HTTPS, and replace the development database credentials.

## Run databases and apps separately

Start the databases:

```powershell
docker compose up mongodb postgres
```

Backend, from the `backend` directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

Frontend, from the `frontend` directory:

```powershell
npm install
npm run dev
```

Open http://localhost:5173. To point the frontend at a different API origin, define `VITE_API_URL` before starting Vite.

## Verify

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
cd ../frontend
npm run build
```

The Postman collection is at `postman/SmartTask.postman_collection.json`. The FastAPI endpoints are documented automatically at `/docs`.
