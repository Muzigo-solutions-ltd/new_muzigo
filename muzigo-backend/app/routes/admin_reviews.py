from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.deps import get_current_user
from app.models import UserRole, AdminReviewQueue, ReviewStatus, TruckerKyc, TruckerKycStatus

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
    # Update KYC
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