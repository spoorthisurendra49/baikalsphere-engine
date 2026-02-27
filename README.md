# BaikalSphere Enterprise Policy Engine

Production-Ready Enterprise Policy Engine System for Baikalsphere Analytics Platform.

## Features Built
- **Authentication**: JWT Maker-Checker roles
- **Dashboard & Policy Engine Main Page**: List, filter, statuses, modern premium UI.
- **Dynamic LHS Builder**: Recursive Next.js builder canvas with Zustand state.
- **Rule Engine Visual Builder**: Drag-and-drop hierarchy JSON editor.
- **Backend**: FastAPI with asyncpg, PostgreSQL for relational schema, MongoDB for recursive rule trees.
- **Simulation Engine**: Robust Python recursive evaluator logic (`backend/evaluator.py`).
- **Maker-Checker Logic**: Full relational tracking (`approvals` endpoint mappings UI representation).

## Tech Stack
* **Frontend**: Next.js 14 App Router, TailwindCSS, Zustand, React Hook Form, Zod, Axios.
* **Backend**: Python 3.11, FastAPI, SQLAlchemy (Async), Motor (Async Mongo Driver).
* **Databases**: PostgreSQL (Relational metadata) & MongoDB (Document structural data).

## Deployment Instructions

### Local Development via Docker Compose
Simply run:
```bash
docker-compose up --build
```
This will spin up the Frontend (3000), Backend FastAPI (8000), PostgreSQL (5432), and MongoDB (27017).

### Production Deployment (Vercel & Render)

**1. Database Setup:**
- **PostgreSQL**: Spin up a Neon DB database. Copy the connection string to `DATABASE_URL` (ensure you use `postgresql+asyncpg://...`)
- **MongoDB**: Create an Atlas cluster. Copy the URI to `MONGO_URL`.

**2. Backend (Render.com)**
- Create a new Web Service on Render.
- Point to `backend/` as the root directory.
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port 10000`
- Add environment variables (`DATABASE_URL`, `MONGO_URL`, `SECRET_KEY`).

**3. Frontend (Vercel)**
- Import the repo in Vercel.
- Framework Preset: Next.js.
- Root Directory: `frontend`
- Environment Variables: `NEXT_PUBLIC_API_URL` -> URL of the deployed Render backend (e.g., `https://baikal-backend.onrender.com/api/v1`).
- Hit Deploy.
