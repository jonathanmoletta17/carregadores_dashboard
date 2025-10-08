# syntax=docker/dockerfile:1
FROM python:3.11-slim

WORKDIR /app

# Sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copia requisitos
COPY apps/carregadores/backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copia cÃ³digo
COPY . /app

# ExposiÃ§Ã£o
EXPOSE 8000

# ExecuÃ§Ã£o
CMD [ python, -m, uvicorn, apps.carregadores.backend.main:app, --host, 0.0.0.0, --port, 8000]
