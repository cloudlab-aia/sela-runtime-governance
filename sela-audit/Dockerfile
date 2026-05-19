FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    libpq-dev gcc postgresql-client dos2unix \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN dos2unix wait-for-postgres.sh && chmod +x wait-for-postgres.sh

ENV APP_MODULE=app:app
ENV HOST=0.0.0.0
ENV PORT=8002

EXPOSE 8002

CMD ["./wait-for-postgres.sh"]
