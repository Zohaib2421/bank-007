# Bank-007 — Autonomous Personal Finance Agent

An AI-powered agent that continuously manages personal cash flow by monitoring financial accounts, tracking budgets, and dynamically adjusting financial plans.

## Tech Stack

- **Backend:** Python 3.12, FastAPI, Motor (async MongoDB), APScheduler
- **Frontend:** Next.js, TypeScript, ShadCN/ui, Tailwind CSS, Recharts
- **Database:** MongoDB 7
- **Financial Data:** Plaid API
- **Infrastructure:** Docker Compose

## Getting Started

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.12+ (for local backend development)

### Setup

1. Copy the environment file and fill in your credentials:

```bash
cp .env.example .env
```

2. Start all services with Docker Compose:

```bash
docker compose up --build
```

3. Access the application:
   - **Frontend:** http://localhost:3000
   - **Backend API:** http://localhost:8000
   - **API Health Check:** http://localhost:8000/health

### Local Development (without Docker)

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
bank-007/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI entry point
│   │   ├── config.py         # Environment configuration
│   │   ├── database.py       # MongoDB connection
│   │   ├── routers/          # API route handlers
│   │   ├── services/         # Business logic
│   │   ├── models/           # Pydantic request/response models
│   │   └── schemas/          # MongoDB document schemas
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js pages (App Router)
│   │   ├── components/       # React components
│   │   └── lib/              # Utilities and API client
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── .env.example
```
