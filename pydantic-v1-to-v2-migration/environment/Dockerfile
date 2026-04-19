FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
      pytest==8.4.1 \
      pydantic==2.9.2 \
      pydantic-settings==2.5.2

COPY app /app/app

RUN ln -s /tests /app/tests
