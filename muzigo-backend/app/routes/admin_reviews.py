from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.deps import get_current_user
from app.models import UserRole, AdminReviewQueue, ReviewStatus, TruckerKyc, TruckerKycStatus
from app.tasks_verification import admin_send_email, admin_send_sms

router = APIRouter(prefix="/admin/reviews", tags=["admin"])

@router.get("")
def list_reviews(status: str = "open", user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.admin:
		raise HTTPException(status_code=403, detail="Forbidden")
	st = ReviewStatus[status] if status in ReviewStatus.__members__ else ReviewStatus.open
	rows = db.query(AdminReviewQueue).filter(AdminReviewQueue.status == st).all()
	return [{"id": r.id, "subject_user_id": r.subject_user_id, "status": r.status.value, "payload": r.payload} for r in rows]

@router.get("/{rid}")
def get_review(rid: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.admin:
		raise HTTPException(status_code=403, detail="Forbidden")
	r = db.query(AdminReviewQueue).get(rid)
	if not r:
		raise HTTPException(status_code=404, detail="Not found")
	return {"id": r.id, "status": r.status.value, "payload": r.payload}

@router.post("/{rid}/decision")
def decision(rid: str, body: dict, user=Depends(get_current_user), db: Session = Depends(get_db)):
	if user.role != UserRole.admin:
		raise HTTPException(status_code=403, detail="Forbidden")
	r = db.query(AdminReviewQueue).get(rid)
	if not r:
		raise HTTPException(status_code=404, detail="Not found")
	dec = body.get("decision")
	notes = body.get("notes")
	if dec not in ("approved", "rejected"):
		raise HTTPException(status_code=400, detail="Invalid decision")
	kyc_id = r.payload.get("kyc_id") if r.payload else None
	if kyc_id:
		k = db.query(TruckerKyc).get(kyc_id)
		if k:
			k.status = TruckerKycStatus.approved if dec == "approved" else TruckerKycStatus.rejected
			db.add(k)
	r.status = ReviewStatus.closed
	r.notes = notes
	db.add(r)
	db.commit()
	return {"status": "ok"}

# New: simple admin messaging endpoints
@router.post("/notify/email")
def notify_email(body: dict, user=Depends(get_current_user)):
	if user.role != UserRole.admin:
		raise HTTPException(status_code=403, detail="Forbidden")
	recipients = body.get("recipients") or []
	subject = body.get("subject") or ""
	html = body.get("html") or ""
	if not recipients or not subject:
		raise HTTPException(status_code=400, detail="Missing recipients or subject")
	admin_send_email.delay(recipients, subject, html)
	return {"status": "queued"}

@router.post("/notify/sms")
def notify_sms(body: dict, user=Depends(get_current_user)):
	if user.role != UserRole.admin:
		raise HTTPException(status_code=403, detail="Forbidden")
	phones = body.get("phones") or []
	text = body.get("text") or ""
	if not phones or not text:
		raise HTTPException(status_code=400, detail="Missing phones or text")
	admin_send_sms.delay(phones, text)
	return {"status": "queued"} 