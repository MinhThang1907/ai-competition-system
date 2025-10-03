import pandas as pd
import os
import boto3
from .celery_app import celery

@celery.task(name="app.workers.tasks.score_submission")
def score_submission(submission_id: str, s3_key: str):
    try:
        labels_path = "/data/labels.csv"
        subs_path = f"/tmp/{submission_id}.csv"

        s3 = boto3.client(
            "s3",
            endpoint_url=os.getenv("S3_ENDPOINT", "http://minio:9000"),
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "minioadmin"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin"),
        )
        bucket = os.getenv("S3_BUCKET", "ai-competition")
        s3.download_file(bucket, s3_key, subs_path)

        labels = pd.read_csv(labels_path)
        subs = pd.read_csv(subs_path)

        merged = labels.merge(subs, on="id", suffixes=("_true", "_pred"))
        correct = (merged["label_true"] == merged["label_pred"]).sum()
        total = len(merged)
        accuracy = correct / total

        print(f"[Worker] Submission {submission_id} scored: {accuracy:.4f}")
        return {"submission_id": submission_id, "score": accuracy}
    except Exception as e:
        print(f"[Worker] Failed to score submission {submission_id}: {e}")
        return {"submission_id": submission_id, "error": str(e)}
