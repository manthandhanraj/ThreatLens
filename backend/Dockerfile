# Build context is the repo root (see docker-compose.yml)
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

COPY backend/requirements.txt .
RUN pip install -r requirements.txt psycopg[binary]

COPY backend/app ./app
COPY ml_models ./ml_models
COPY scripts ./scripts
COPY data/samples ./data/samples

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
