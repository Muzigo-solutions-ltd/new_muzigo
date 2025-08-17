from celery import Celery
from app.config import settings

celery = Celery('muzigo', broker=settings.REDIS_URL, backend=settings.REDIS_URL, include=[
    'app.tasks_verification', 'app.tasks_kyc'
]) 