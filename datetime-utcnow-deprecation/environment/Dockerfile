FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pytest==8.4.1

COPY app /app/app

RUN ln -s /tests /app/tests
