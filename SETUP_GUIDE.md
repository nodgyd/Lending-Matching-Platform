# Setup Guide

Install required software and run the project from scratch.

---

## Table of contents

1. [Prerequisites](#1-prerequisites)
2. [Install software](#2-install-software)
3. [Get the project](#3-get-the-project)
4. [Run the project](#4-run-the-project)
5. [Verify](#5-verify)
6. [Troubleshooting](#6-troubleshooting)

---

## 1. Prerequisites

| Software     | Version | When needed |
|-------------|---------|-------------|
| **Git**     | Any     | Clone repo |
| **Python**  | 3.11+   | Backend (manual) |
| **Node.js** | 18+     | Frontend (manual) |
| **PostgreSQL** | 15+ | Database (manual only) |
| **Docker**  | Latest  | Optional; runs everything in containers |

- **Docker:** Git + Docker Desktop only.
- **Manual:** Git, Python 3.11+, Node 18+, PostgreSQL 15+.

---

## 2. Install software

### Git

- **Windows:** https://git-scm.com/download/win — enable “Git from the command line.”
- **macOS:** `xcode-select --install` or https://git-scm.com/download/mac
- **Linux:** `sudo apt install git` (Ubuntu) or `sudo dnf install git` (Fedora)

Verify: `git --version`

### Python 3.11+ (manual backend)

- **Windows:** https://www.python.org/downloads/ — check **“Add Python to PATH.”**
- **macOS:** https://www.python.org/downloads/macos/ or `brew install python@3.11`
- **Linux:** `sudo apt install python3.11 python3.11-venv` (Ubuntu)

Verify: `python --version` or `python3 --version` (must be 3.11+).

### Node.js 18+ (manual frontend)

- **All:** https://nodejs.org/ — use LTS (18 or 20).

Verify: `node --version`, `npm --version` (Node ≥18, npm ≥9).

### PostgreSQL 15+ (manual only)

- **Windows:** https://www.postgresql.org/download/windows/
- **macOS:** https://postgresapp.com/ or `brew install postgresql@15`
- **Linux:** `sudo apt install postgresql-15` (Ubuntu)

Ensure the service is running. Create the database in a later step.

Verify (optional): `psql --version`

### Docker (optional)

- **Windows/macOS:** https://www.docker.com/products/docker-desktop/ — install and start; wait until fully running.
- **Linux:** https://docs.docker.com/engine/install/

Verify: `docker --version`, `docker-compose --version`

---

## 3. Get the project

**Clone:**

```bash
git clone <repository-url> "Lender Matching Platform"
cd "Lender Matching Platform"
```

**Or use existing folder:** Extract if needed, open a terminal, `cd` to the project root. You should see `backend`, `frontend`, `docker-compose.yml`, `README.md`.

---

## 4. Run the project

### Option A: Docker

1. In project root:

   ```bash
   docker-compose up -d --build
   ```

   First run may take a few minutes.

2. Seed (one-time):

   ```bash
   docker-compose exec backend python -m scripts.seed_lenders
   ```

   “Lenders already seeded” is fine.

3. Open:

   | Service   | URL |
   |-----------|-----|
   | Web app   | http://localhost:3000 |
   | API docs  | http://localhost:8000/docs |
   | Health    | http://localhost:8000/health |

**Stop:** `docker-compose down`

### Option B: Manual

**1. Database**

Create database `lender_matching` (pgAdmin, psql, or any client). Note user/password for the connection URL.

**2. Backend**

```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate
```

If PowerShell blocks scripts: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` (once).

```bash
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env  # macOS/Linux
```

Edit `.env`: set `DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/lender_matching`

```bash
alembic upgrade head
python -m scripts.seed_lenders
uvicorn app.main:app --reload
```

Leave this terminal open. Backend: http://localhost:8000

**3. Frontend (new terminal)**

```bash
cd frontend
npm install
npm run dev
```

Open the URL shown (e.g. http://localhost:5173).

| Service   | URL |
|-----------|-----|
| Web app   | http://localhost:5173 |
| API docs  | http://localhost:8000/docs |
| Health    | http://localhost:8000/health |

---

## 5. Verify

1. **Backend:** http://localhost:8000/health → `{"status":"ok"}`. Try GET /api/v1/applications at http://localhost:8000/docs.
2. **Frontend:** Open app URL; use Applications, New Application, Lender Policies. Create an application, open it, click **Run Lender Match** — you should see match results.
3. **Tests (optional):** In `backend` with venv active: `pytest tests/ -v -m "not integration"`

---

## 6. Troubleshooting

**Docker not running / “cannot find file”**  
Start Docker Desktop; wait until ready; run `docker-compose up -d --build` again.

**Containers not loading**  
`docker-compose ps`; `docker-compose logs backend` or `logs frontend`; restart with `docker-compose up -d --build`.

**Port in use (3000, 5173, 8000, 5432)**  
Stop the other process or change the port in `docker-compose.yml`.

**“python not found” / “pip not found”**  
Reinstall Python with “Add to PATH” (Windows). Try `python3` / `pip3` on macOS/Linux.

**Database error / connection refused**  
Create `lender_matching`; ensure PostgreSQL is running; check `DATABASE_URL` in `.env`.

**Frontend “Failed to fetch”**  
Backend must run at http://localhost:8000. Adjust Vite proxy or env if using another host/port.

**“Lenders already seeded”**  
Expected; sample lenders are present.

**Clean reinstall**  
Backend: remove `venv`, recreate, `pip install -r requirements.txt`. Frontend: remove `node_modules`, `npm install`.

---

## Summary

| Step       | Docker                    | Manual |
|------------|---------------------------|--------|
| Install    | Git, Docker Desktop       | Git, Python 3.11+, Node 18+, PostgreSQL 15+ |
| Database   | Auto                      | `CREATE DATABASE lender_matching` |
| Backend    | `docker-compose up -d --build` | venv → pip install → .env → alembic → seed → uvicorn |
| Frontend   | In Docker                 | npm install → npm run dev |
| App URL    | http://localhost:3000     | http://localhost:5173 |
| API docs   | http://localhost:8000/docs | http://localhost:8000/docs |

See [README.md](README.md), [EVALUATION_CRITERIA.md](EVALUATION_CRITERIA.md), [DECISIONS.md](DECISIONS.md) for more.
