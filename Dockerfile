FROM python:3.12-slim AS base
LABEL org.opencontainers.image.source="https://github.com/Rajendrakumar03/Zoeing"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN useradd -m appuser && chown -R appuser /app
USER appuser

EXPOSE 8000
CMD ["gunicorn", "zo_products.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]