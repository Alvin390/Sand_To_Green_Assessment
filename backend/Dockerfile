# Build context is the repo root (see docker-compose.yml) so we can pull in
# both the backend package and the static frontend in one image.
FROM python:3.12-slim

# No .pyc files, and unbuffered stdout so container logs show up immediately.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first. This layer is cached unless requirements change,
# which keeps rebuilds fast while iterating on app code.
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY frontend ./frontend

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
