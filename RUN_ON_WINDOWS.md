# Run on Windows

Use **PowerShell** or **Command Prompt**. Follow steps in order.

---

## Prerequisites

1. **Python 3.11+** — https://www.python.org/downloads/ — check **“Add Python to PATH.”**
2. **Node.js 18+** — https://nodejs.org/
3. **PostgreSQL 15+** (Option B only) — https://www.postgresql.org/download/windows/ — note the `postgres` user password.
4. **Docker Desktop** (Option A only) — https://www.docker.com/products/docker-desktop/ — start it and wait until fully running before using `docker-compose`.

---

## Option A: Docker (recommended)

**1. Start Docker Desktop**  
Open from Start menu; wait until fully started. If you see “The system cannot find the file specified” or “dockerDesktopLinuxEngine,” Docker is not running.

**2. Build and start**

```powershell
cd "C:\Users\Admin 001\Desktop\Lender Matching Platform"
docker-compose up -d --build
```

First run may take a few minutes.

**3. Check containers**

```powershell
docker-compose ps
```

Expect **db**, **backend**, **frontend** with status **Up**.

**4. Open app**

- Frontend: http://localhost:3000  
- API docs: http://localhost:8000/docs  
- Health: http://localhost:8000/health  

**5. Stop**

```powershell
docker-compose down
```

---

## Option B: Manual (no Docker)

**Step 1: PostgreSQL**

- Start PostgreSQL (e.g. from Services or `pg_ctl start`).
- Create database (psql or pgAdmin):

```sql
CREATE DATABASE lender_matching;
```

Use your postgres user/password in the URL below if different from `postgres`/`postgres`.

**Step 2: Backend**

```powershell
cd "C:\Users\Admin 001\Desktop\Lender Matching Platform\backend"

python -m venv venv
.\venv\Scripts\Activate.ps1
# If execution policy error (once): Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

pip install -r requirements.txt
copy .env.example .env
# Edit .env: DATABASE_URL=postgresql://postgres:postgres@localhost:5432/lender_matching

alembic upgrade head
python -m scripts.seed_lenders
uvicorn app.main:app --reload
```

Leave window open. Backend: http://localhost:8000

**Step 3: Frontend (new PowerShell window)**

```powershell
cd "C:\Users\Admin 001\Desktop\Lender Matching Platform\frontend"
npm install
npm run dev
```

Open the URL shown (e.g. http://localhost:5173).

---

## Quick test

1. Open frontend: http://localhost:3000 (Docker) or http://localhost:5173 (manual).
2. **New Application** → fill form → submit.
3. Open the application → **Run Lender Match**.
4. Confirm matched/unmatched lenders and reasons.

API docs: http://localhost:8000/docs

---

## Troubleshooting

**“version is obsolete” (Docker)**  
Safe to ignore; or `version` has been removed from this project’s `docker-compose.yml`.

**“unable to get image” / “dockerDesktopLinuxEngine” / “file specified”**  
Docker Desktop is not running. Start it, wait until ready, then `docker-compose up -d` again.

**“npm ci” failed / “package-lock.json” required**  
Frontend uses `npm install`; no lock file needed. Run `docker-compose up -d --build` again.

**“ResolutionImpossible” / pip conflict**  
Try: `docker-compose build --no-cache backend` then `docker-compose up -d`.

**“exec /entrypoint.sh: no such file or directory”**  
Backend uses a Python entrypoint (`entrypoint.py`) to avoid Windows CRLF issues. Rebuild: `docker-compose up -d --build backend`.

**502 Bad Gateway (nginx)**  
The frontend proxies `/api` to the backend; 502 means the backend is not responding. Check `docker-compose ps` and `docker-compose logs backend`; restart with `docker-compose up -d --build backend`, wait for "Uvicorn running," then test http://localhost:8000/health and reload http://localhost:3000.

**Backend unreachable (refused / port 8000)**  
Container may have exited. Check: `docker-compose ps` and `docker-compose logs backend`. Restart: `docker-compose up -d --build backend` and `docker-compose logs -f backend`. Wait for “Starting API…” and “Uvicorn running,” then retry http://localhost:8000/docs.

**“body stream already read” (Lender Policies)**  
Fixed in current API client. Refresh the page; ensure latest `frontend/src/api/client.ts` is in use.

---

## Summary

| Method | Frontend        | API docs                |
|--------|-----------------|--------------------------|
| Docker | http://localhost:3000 | http://localhost:8000/docs |
| Manual | http://localhost:5173 | http://localhost:8000/docs |
