from celery import shared_task
import httpx
from decimal import Decimal
from datetime import datetime
from sqlalchemy.orm import sessionmaker
from app.db import engine
from app.config import settings
from app.models import TruckerKyc, TruckerKycStatus, FaceMatchResult, AdminReviewQueue, ReviewType

SessionLocal = sessionmaker(bind=engine)

@shared_task(name="run_kyc_checks")
def run_kyc_checks(kyc_id: str):
    db = SessionLocal()
    try:
        rec: TruckerKyc | None = db.query(TruckerKyc).get(kyc_id)
        if not rec:
            return False
        score = Decimal("0")
        result = FaceMatchResult.inconclusive
        # Call stub
        try:
            resp = httpx.post(f"{settings.KYC_SIM_URL}/face-match", json={"selfie_url": rec.selfie_url, "id_url": rec.id_front_url}, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                score = Decimal(str(data.get("score", 0)))
                result = FaceMatchResult.match if score >= Decimal("0.5") else FaceMatchResult.no_match
        except Exception:
            pass
        rec.face_match_score = score
        rec.face_match_result = result
        # Decision
        if score >= Decimal(str(settings.FACE_MATCH_THRESHOLD)):
            rec.status = TruckerKycStatus.auto_pass
        else:
            rec.status = TruckerKycStatus.needs_manual_review
            q = AdminReviewQueue(subject_user_id=rec.user_id, type=ReviewType.kyc, payload={"kyc_id": rec.id})
            db.add(q)
        db.add(rec)
        db.commit()
        return True
    finally:
        db.close() 