from celery import Celery
from app.config import settings
from redis import Redis
import json

celery_app = Celery("muzigo_tasks", broker=settings.REDIS_URL, backend=settings.REDIS_URL)
redis = Redis.from_url(settings.REDIS_URL)

@celery_app.task(name="app.tasks.broadcast_job")
def broadcast_job(job_id: str) -> bool:
    payload = json.dumps({"job_id": job_id})
    redis.publish("jobs:broadcast", payload)
    return True
