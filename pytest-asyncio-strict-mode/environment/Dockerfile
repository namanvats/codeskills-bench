FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
      pytest==8.4.1 \
      pytest-asyncio==0.23.8

COPY app /app/app
COPY pyproject.toml /app/pyproject.toml

RUN ln -s /tests /app/tests
