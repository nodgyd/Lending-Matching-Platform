#!/usr/bin/env python3
"""Docker entrypoint: wait for DB, run migrations and seed, then start uvicorn."""
import os
import socket
import subprocess
import sys
import time


def wait_for_db(host: str, port: int, timeout: int = 60) -> None:
    """Wait until the database host:port is reachable."""
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection((host, port), timeout=2):
                return
        except (OSError, socket.error):
            pass
        time.sleep(2)
    raise SystemExit("Database not reachable within timeout")


def main() -> None:
    db_url = os.environ.get("DATABASE_URL", "")
    if "@" in db_url and ":" in db_url:
        parts = db_url.split("@")[-1].split("/")[0].split(":")
        host = parts[0]
        port = int(parts[1]) if len(parts) > 1 else 5432
        print("Waiting for database...")
        wait_for_db(host, port)
    else:
        time.sleep(5)

    for name, cmd in [
        ("migrations", [sys.executable, "-m", "alembic", "upgrade", "head"]),
        ("seed", [sys.executable, "-m", "scripts.seed_lenders"]),
    ]:
        r = subprocess.run(cmd)
        if r.returncode != 0:
            print(f"{name} failed or skipped, continuing...")

    print("Starting API...")
    os.execvp("uvicorn", ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"])


if __name__ == "__main__":
    main()
