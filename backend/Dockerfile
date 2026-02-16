FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

ARG BUILD_TARGET=api

COPY requirements-${BUILD_TARGET}.txt requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY tasks.py .
COPY config_manager.py .
COPY models.py .
COPY logger.py .

RUN mkdir -p logs

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
