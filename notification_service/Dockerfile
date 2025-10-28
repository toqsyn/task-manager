FROM python:3.12-slim

WORKDIR /notification_service

# Install system dependencies
RUN apt-get update && apt-get install -y build-essential curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Start Celery worker by default
CMD ["celery", "-A", "app.celery_app", "worker", "--loglevel=INFO"]
