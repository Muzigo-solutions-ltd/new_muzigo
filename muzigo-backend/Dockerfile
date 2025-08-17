FROM python:3.11-slim

WORKDIR /app

# System deps for weasyprint and building wheels
RUN apt-get update && apt-get install -y \
    build-essential libpango1.0-0 libpangocairo-1.0-0 libffi-dev libcairo2 libgdk-pixbuf2.0-0 libssl-dev wget bash \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

COPY . /app

# Simple entrypoint that waits for DB/Redis, runs migrations, then starts uvicorn
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

CMD ["/entrypoint.sh"] 