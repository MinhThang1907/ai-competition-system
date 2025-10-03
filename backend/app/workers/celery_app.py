from celery import Celery
import os

# Tạo instance Celery
celery = Celery(
    "ai_competition",
    broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://redis:6379/0"),
)

# Auto-discover tasks trong app.workers
celery.autodiscover_tasks(["app.workers"])
