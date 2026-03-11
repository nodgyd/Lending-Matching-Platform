# Lender Matching Platform

A loan underwriting and lender matching system that evaluates business loan applications against multiple lenders' credit policies.

**For a complete introduction to what the system can do and how it works,** see **[SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)**.

## Architecture Overview

### Clean Architecture Principles
- **Domain Layer**: Business entities and value objects (framework-agnostic)
- **Application Layer**: Use cases and business logic (services)
- **Infrastructure Layer**: Database, external APIs, file storage
- **Presentation Layer**: REST API and Web UI

### Project Structure

```
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── api/               # REST endpoints (thin controllers)
│   │   ├── core/              # Config, exceptions, shared utilities
│   │   ├── domain/            # Domain models & value objects
│   │   ├── infrastructure/    # DB models, external integrations
│   │   ├── repositories/      # Data access (Repository pattern)
│   │   ├── services/          # Business logic (Service layer)
│   │   ├── matching/          # Extensible matching engine + policy checks
│   │   └── parsers/           # PDF parsing (placeholder)
│   └── tests/
├── frontend/                   # React + TypeScript
│   └── src/
│       ├── api/               # API client & types
│       ├── components/        # Reusable UI components
│       ├── features/          # Feature modules
│       └── hooks/             # Custom React hooks
├── docker-compose.yml         # PostgreSQL, backend, frontend
└── docs/                      # API documentation
```

**New to the project?** See **[SETUP_GUIDE.md](SETUP_GUIDE.md)** for step-by-step setup from installing software to running the app (Docker or manual).

## Local Development Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Docker (optional, for containerized setup)

### Quick Start with Docker

```bash
docker-compose up -d
# Backend: http://localhost:8000
# Frontend: http://localhost:5173
# API Docs: http://localhost:8000/docs
```

### Manual Setup

**1. Database**
```bash
createdb lender_matching
# Or: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine
```

**2. Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/lender_matching
alembic upgrade head
python -m scripts.seed_lenders
uvicorn app.main:app --reload
```

**3. Frontend**
```bash
cd frontend
npm install
npm run dev
```

**4. Tests**
```bash
cd backend && pytest tests/ -v
```

## API Documentation

**CRUD and lender policy management are implemented as RESTful API endpoints** (per assignment). Use **http://localhost:8000/docs** (Swagger) to perform Create, Read, Update, Delete.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/applications` | GET, POST | List/create applications |
| `/api/v1/applications/{id}` | GET, PATCH, DELETE | Application CRUD |
| `/api/v1/matching/applications/{id}/run` | POST | Run lender matching |
| `/api/v1/lenders` | GET, POST | List/create lenders |
| `/api/v1/lenders/{id}` | GET, PATCH, DELETE | Lender CRUD |
| `/api/v1/lenders/{id}/policies` | POST | Add policy |
| `/api/v1/lenders/{lender_id}/policies/{policy_id}` | PATCH, DELETE | Update/delete policy |
| `/api/v1/lenders/{lender_id}/policies/{policy_id}/criteria` | POST | Add criterion |
| `/api/v1/lenders/.../policies/.../criteria/{criterion_id}` | PATCH, DELETE | Update/delete criterion |
| `/api/v1/lenders/.../policies/.../programs` | POST | Add program |
| `/api/v1/lenders/.../policies/.../programs/{program_id}` | PATCH, DELETE | Update/delete program |

- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

See [DECISIONS.md](DECISIONS.md) for design decisions and extensibility notes.  
See **[REQUIREMENTS_IMPLEMENTATION.md](REQUIREMENTS_IMPLEMENTATION.md)** for how the five assignment requirements (parse/normalize policies, evaluate applications, best match with reasoning, add/edit checks, workflow for adding lenders from PDFs) are implemented.

## Tech & Framework Summary

- **Backend**
  - **Language**: Python 3.11+
  - **Framework**: FastAPI (async REST API, Pydantic validation, OpenAPI/Swagger docs)
  - **ORM / DB**: SQLAlchemy + Alembic migrations, PostgreSQL 15
  - **Architecture**: Services + Repositories + Matching Engine, custom exceptions, typed domain models
  - **Testing**: pytest (unit tests for checks, integration-style tests for matching engine)

- **Matching Engine**
  - **Module**: `app/matching`
  - **Pattern**: Strategy-style `BasePolicyCheck` with a central registry (`CHECK_REGISTRY`)
  - **Models**: `ApplicationContext` + `CheckResult` dataclasses, normalized lender policies (programs + criteria)

- **Frontend**
  - **Language**: TypeScript
  - **Framework/Build**: React + Vite
  - **Styling**: Tailwind CSS with a small design system (`index.css`, custom buttons, inputs, cards)
  - **State / Routing**: React hooks + `react-router-dom`
  - **API Client**: Custom `api/client.ts` with typed responses and centralized error handling

- **Tooling & Dev Experience**
  - **Package managers**: `pip` + `requirements.txt` (backend), `npm` (frontend)
  - **Containers**: `docker-compose` for PostgreSQL, backend, and frontend
  - **Docs**: Auto-generated Swagger (`/docs`), ReDoc (`/redoc`), project docs in `README.md`, `DECISIONS.md`, `EVALUATION_CRITERIA.md`, and `TEST_DATA_SCENARIOS.md`

## License

Proprietary - Kaaj Engineering Assignment
