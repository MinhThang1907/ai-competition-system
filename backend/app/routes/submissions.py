from fastapi import APIRouter, HTTPException
import boto3, uuid, os
from app.workers.tasks import score_submission

S3_BUCKET = os.getenv("S3_BUCKET", "ai-competition")
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://minio:9000")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")

s3 = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

router = APIRouter()

# Tạm lưu submissions trong RAM
submissions_db = {}


@router.post("/submit-file")
def submit_file(team_id: int, challenge_id: int):
    sub_id = uuid.uuid4().hex
    key = f"submissions/{challenge_id}/{team_id}/{sub_id}.csv"

    # Tạo pre-signed URL để user upload submission.csv trực tiếp lên MinIO
    url = s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": S3_BUCKET, "Key": key},
        ExpiresIn=3600,
    )

    submissions_db[sub_id] = {
        "key": key,
        "team": team_id,
        "challenge": challenge_id,
        "status": "uploading",
    }

    return {
        "submission_id": sub_id,
        "upload_url": url,
        "s3_key": key
    }


@router.post("/submissions/{sub_id}/complete")
def complete_submission(sub_id: str):
    if sub_id not in submissions_db:
        raise HTTPException(status_code=404, detail="Submission not found")

    data = submissions_db[sub_id]

    # enqueue job cho worker, truyền cả submission_id + s3_key
    score_submission.delay(sub_id, data["key"])

    submissions_db[sub_id]["status"] = "queued"
    return {"status": "queued", "submission_id": sub_id}
