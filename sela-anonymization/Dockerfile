FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_HOST=0.0.0.0
ENV FLASK_PORT=8001
ENV FLASK_DEBUG=False

EXPOSE 8001

CMD ["python", "app.py"]
