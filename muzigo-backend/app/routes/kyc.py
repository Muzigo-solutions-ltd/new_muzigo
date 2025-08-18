from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.db import get_db
from app.deps import get_current_user
from app.models import UserRole, TruckerKyc, TruckerKycStatus, AdminReviewQueue, ReviewType
from app.tasks_kyc import run_kyc_checks

router = APIRouter(prefix="/kyc", tags=["kyc"]) 

@router.get("/trucker")
def get_trucker_kyc(user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.trucker:
		raise HTTPException(status_code=403, detail="Forbidden")
	rec = db.query(TruckerKyc).filter(TruckerKyc.user_id == user.id).order_by(TruckerKyc.created_at.desc()).first()
	if not rec:
		return {"status": "none"}
	return {
		"id": rec.id,
		"status": rec.status.value,
		"id_type": rec.id_type,
		"id_number": rec.id_number,
		"id_country": rec.id_country,
		"id_expiry": rec.id_expiry,
		"id_front_url": rec.id_front_url,
		"id_back_url": rec.id_back_url,
		"selfie_url": rec.selfie_url,
		"face_match_score": str(rec.face_match_score) if rec.face_match_score else None,
		"face_match_result": rec.face_match_result.value if rec.face_match_result else None,
	}

@router.post("/trucker")
def upsert_trucker_kyc(draft: dict, user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.trucker:
		raise HTTPException(status_code=403, detail="Forbidden")
	# Work on latest non-submitted record, otherwise create new draft
	rec = db.query(TruckerKyc).filter(TruckerKyc.user_id == user.id, TruckerKyc.status != TruckerKycStatus.submitted).order_by(TruckerKyc.created_at.desc()).first()
	if not rec:
		rec = TruckerKyc(user_id=user.id)
	# Accept URLs or metadata in draft
	rec.id_type = draft.get("id_type") or rec.id_type
	rec.id_number = draft.get("id_number") or rec.id_number
	rec.id_country = draft.get("id_country") or rec.id_country
	rec.id_expiry = draft.get("id_expiry") or rec.id_expiry
	rec.id_front_url = draft.get("id_front_url") or rec.id_front_url
	rec.id_back_url = draft.get("id_back_url") or rec.id_back_url
	rec.selfie_url = draft.get("selfie_url") or rec.selfie_url
	rec.status = TruckerKycStatus.draft
	db.add(rec)
	db.commit()
	db.refresh(rec)
	return {"id": rec.id}

@router.get("/trucker/status")
def kyc_status(user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.trucker:
		raise HTTPException(status_code=403, detail="Forbidden")
	rec = db.query(TruckerKyc).filter(TruckerKyc.user_id == user.id).order_by(TruckerKyc.created_at.desc()).first()
	if not rec:
		return {"status": "none"}
	return {"status": rec.status.value, "face_match_score": str(rec.face_match_score) if rec.face_match_score else None, "face_match_result": rec.face_match_result.value if rec.face_match_result else None}

@router.post("/trucker/submit")
def kyc_submit(user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.trucker:
		raise HTTPException(status_code=403, detail="Forbidden")
	rec = db.query(TruckerKyc).filter(TruckerKyc.user_id == user.id).order_by(TruckerKyc.created_at.desc()).first()
	if not rec:
		raise HTTPException(status_code=400, detail="No KYC draft")
	rec.status = TruckerKycStatus.submitted
	db.add(rec); db.commit()
	run_kyc_checks.delay(rec.id)
	return {"status": "submitted"} 