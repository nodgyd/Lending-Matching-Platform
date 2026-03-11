FROM python:3.11-slim

WORKDIR /app

# System deps for PostgreSQL client and PDF/image libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PYTHONPATH=/app
ENTRYPOINT ["python", "/app/entrypoint.py"]
