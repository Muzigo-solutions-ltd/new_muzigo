from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from app.db import get_db
from app.deps import get_current_user
from app.models import RefreshSession

router = APIRouter(prefix="/me", tags=["me"])

@router.get("")
def me(user = Depends(get_current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role.value,
        "is_email_verified": user.is_email_verified,
        "is_phone_verified": user.is_phone_verified,
        "status": user.status.value if user.status else None,
    }

@router.get("/security/sessions")
def sessions(user = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(RefreshSession).filter(RefreshSession.user_id == user.id, RefreshSession.revoked_at == None).all()
    return [
        {
            "id": r.id,
            "ip": r.ip,
            "user_agent": r.user_agent,
            "created_at": r.created_at,
            "expires_at": r.expires_at,
        }
        for r in rows
    ]

@router.post("/security/sessions/revoke")
def revoke_sessions(body: dict, user = Depends(get_current_user), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    sid = body.get("id")
    if sid:
        r = db.query(RefreshSession).filter(RefreshSession.id == sid, RefreshSession.user_id == user.id, RefreshSession.revoked_at == None).first()
        if r:
            r.revoked_at = now
            db.add(r)
            db.commit()
        return {"status": "ok"}
    # revoke all
    rows = db.query(RefreshSession).filter(RefreshSession.user_id == user.id, RefreshSession.revoked_at == None).all()
    for r in rows:
        r.revoked_at = now
        db.add(r)
    db.commit()
    return {"status": "ok"} 