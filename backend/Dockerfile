FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app

ENV S3_BUCKET=ai-competition
ENV S3_ENDPOINT=http://minio:9000
ENV AWS_ACCESS_KEY_ID=minioadmin
ENV AWS_SECRET_ACCESS_KEY=minioadmin

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
