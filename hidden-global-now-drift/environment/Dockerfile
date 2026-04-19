FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
      pytest==8.4.1 \
      freezegun==1.5.1

COPY app /app/app

RUN ln -s /tests /app/tests
