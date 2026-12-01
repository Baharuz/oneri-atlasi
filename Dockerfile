# Stage 1: Frontend (React + Vite + TypeScript) derlemesi
FROM node:22-alpine AS frontend-build
WORKDIR /app/src/frontend
COPY src/frontend/package.json src/frontend/package-lock.json ./
RUN npm ci
COPY src/frontend/ ./
RUN npm run build

# Stage 2: Backend (FastAPI + SQLAlchemy + Alembic) ve statik ön yüz sunumu
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app/src/backend

COPY src/backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/backend/ ./
COPY --from=frontend-build /app/src/frontend/dist /app/src/frontend/dist

ENV STATIC_DIR=/app/src/frontend/dist

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && python seed.py && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
