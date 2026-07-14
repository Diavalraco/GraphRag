# GraphRAG Healthcare Credentialing AI

A local-first Healthcare Credentialing AI application built with FastAPI, SQLAlchemy, SQLite, React, TailwindCSS, Axios, and Groq.

The app uses relational tables as a lightweight graph layer. Providers connect to licenses, hospitals, specialties, insurance networks, OIG screening records, NPDB records, and credentialing status records through SQLAlchemy relationships and a generic `graph_relationships` table. `GraphService` traverses those relationships in Python, builds graph context, and sends only that context to Groq.

## Stack

Backend:

- FastAPI
- Python
- SQLAlchemy async ORM
- SQLite by default
- Groq API with `llama-3.3-70b-versatile`

Frontend:

- React
- TailwindCSS
- Axios
- Lucide icons

No Docker, Kubernetes, Neo4j, Redis, Kafka, Celery, or paid service is required.

## Project Structure

```text
.
├── graph
├── llm
├── models
├── repositories
├── routers
├── schemas
├── scripts
├── services
├── utils
├── frontend
├── main.py
├── database.py
├── config.py
└── requirements.txt
```

## Backend Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m scripts.seed
uvicorn main:app --reload
```

The API will run at:

```text
http://localhost:8000
```

API docs:

```text
http://localhost:8000/docs
```

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The frontend will run at:

```text
http://localhost:5173
```

## Environment Variables

Backend `.env`:

```text
DATABASE_URL=sqlite+aiosqlite:///./credentialing.db
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile
BACKEND_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Frontend `frontend/.env`:

```text
VITE_API_URL=http://localhost:8000
```

If `GROQ_API_KEY` is empty, graph retrieval still works and chat returns a configuration message instead of calling another model.

## Endpoints

- `GET /providers`
- `GET /providers/{id}`
- `POST /chat`
- `GET /relationships/{provider_id}`
- `GET /credentialing-status/{provider_id}`
- `GET /search`
- `GET /health`

## Example Questions

- Why was Dr. John Smith rejected?
- Which providers have expired licenses?
- Who works at Sunrise Hospital?
- Which providers accept Aetna?
- Show all cardiologists in Nevada.
- Find providers that failed OIG verification.
- Show providers waiting for credentialing approval.

## Free Deployment

Render or Railway backend:

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Add `GROQ_API_KEY`
- Use SQLite for simple demos or set `DATABASE_URL` to a free PostgreSQL URL
- Run `python -m scripts.seed` once before the first demo if using an empty database

Vercel frontend:

- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Set `VITE_API_URL` to the deployed backend URL

Supabase PostgreSQL is optional. For PostgreSQL, install an async driver such as `asyncpg` and set `DATABASE_URL` to a SQLAlchemy async PostgreSQL URL.
