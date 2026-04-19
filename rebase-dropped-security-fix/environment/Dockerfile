FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir pytest==8.4.1

COPY app /app/app
COPY gitdir /app/.git

RUN git config --global --add safe.directory /app \
 && git -C /app config user.email "verifier@example.com" \
 && git -C /app config user.name "Verifier"

RUN ln -s /tests /app/tests
