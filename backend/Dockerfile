FROM python:3.12-slim

WORKDIR /app

COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt

COPY app.py .

EXPOSE ${PORT:-8000}

# Use $PORT if Render (or any host) injects it; fall back to 8000 locally
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}
