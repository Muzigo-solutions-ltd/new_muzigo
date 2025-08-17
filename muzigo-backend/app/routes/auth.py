from fastapi import APIRouter, Depends, HTTPException, Request, Response, Cookie
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.db import get_db
from app.models import User, UserRole, RefreshSession, VerificationToken, VerifyPurpose, VerifyChannel
from app.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.config import settings
import hashlib
from app.rate_limit import allow
from app.tasks_verification import send_email_verification, send_sms_otp
import secrets

router = APIRouter(prefix="/auth", tags=["auth"]) 


class RegisterBusinessPayload(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    business_name: str


class RegisterTruckerPayload(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str


@router.post("/register/business")
def register_business(payload: RegisterBusinessPayload, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.phone == payload.phone)).first():
        raise HTTPException(status_code=409, detail="Account exists")
    u = User(role=UserRole.business, name=payload.name, email=payload.email.lower(), phone=payload.phone, password_hash=hash_password(payload.password))
    db.add(u)
    db.commit()
    return {"status": "ok"}


@router.post("/register/trucker")
def register_trucker(payload: RegisterTruckerPayload, db: Session = Depends(get_db)):
    if db.query(User).filter((User.email == payload.email) | (User.phone == payload.phone)).first():
        raise HTTPException(status_code=409, detail="Account exists")
    u = User(role=UserRole.trucker, name=payload.name, email=payload.email.lower(), phone=payload.phone, password_hash=hash_password(payload.password))
    db.add(u)
    db.commit()
    return {"status": "ok"}


class LoginPayload(BaseModel):
    identifier: str
    password: str


def _set_auth_cookies(resp: Response, access: str, refresh: str):
    if settings.USE_COOKIES:
        cookie_domain = settings.COOKIE_DOMAIN
        # Access token short-lived cookie (optional)
        resp.set_cookie("access_token", access, httponly=True, secure=False, samesite="Lax", max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60, domain=cookie_domain)
        # Refresh token cookie
        resp.set_cookie("refresh_token", refresh, httponly=True, secure=False, samesite="Lax", max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*86400, domain=cookie_domain)


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


@router.post("/login")
def login(payload: LoginPayload, response: Response, request: Request, db: Session = Depends(get_db)):
    idf = payload.identifier.strip().lower()
    user = db.query(User).filter((User.email == idf) | (User.phone == idf)).first()
    if not user or not user.password_hash or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    user.last_login_at = datetime.now(timezone.utc)
    access = create_access_token(user.id)
    refresh = create_refresh_token(user.id)
    # Persist refresh session
    sess = RefreshSession(user_id=user.id, refresh_token_hash=_hash(refresh), user_agent=request.headers.get("user-agent"), ip=request.client.host, expires_at=datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
    db.add(sess)
    db.add(user)
    db.commit()
    _set_auth_cookies(response, access, refresh)
    return {"access_token": access, "refresh_token": refresh}


class RefreshPayload(BaseModel):
    refresh_token: str | None = None


@router.post("/refresh")
def refresh_tokens(response: Response, request: Request, payload: RefreshPayload | None = None, refresh_cookie: str | None = Cookie(None, alias="refresh_token"), db: Session = Depends(get_db)):
    token = payload.refresh_token if payload and payload.refresh_token else refresh_cookie
    if not token:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    try:
        decoded = decode_token(token)
        if decoded.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user_id = decoded.get("sub")
    # Validate session exists and not revoked/expired
    sess = db.query(RefreshSession).filter(RefreshSession.user_id == user_id, RefreshSession.refresh_token_hash == _hash(token), RefreshSession.revoked_at == None).first()
    if not sess:
        raise HTTPException(status_code=401, detail="Refresh session not found")
    if sess.expires_at and sess.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Refresh token expired")

    # Rotate: revoke old, issue new
    new_refresh = create_refresh_token(user_id)
    new_sess = RefreshSession(user_id=user_id, refresh_token_hash=_hash(new_refresh), user_agent=request.headers.get("user-agent"), ip=request.client.host, expires_at=datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
    sess.revoked_at = datetime.now(timezone.utc)
    sess.replaced_by = new_sess.id
    db.add(new_sess)
    db.add(sess)
    db.commit()

    access = create_access_token(user_id)
    _set_auth_cookies(response, access, new_refresh)
    return {"access_token": access, "refresh_token": new_refresh}


@router.post("/logout")
def logout(refresh_cookie: str | None = Cookie(None, alias="refresh_token"), db: Session = Depends(get_db)):
    if refresh_cookie:
        sess = db.query(RefreshSession).filter(RefreshSession.refresh_token_hash == _hash(refresh_cookie), RefreshSession.revoked_at == None).first()
        if sess:
            sess.revoked_at = datetime.now(timezone.utc)
            db.add(sess)
            db.commit()
    return {"status": "ok"}


class VerifyTokenPayload(BaseModel):
    token: str


class ResendEmailPayload(BaseModel):
    email: EmailStr

@router.post("/send-email-verification")
def send_email_verif(payload: ResendEmailPayload, db: Session = Depends(get_db)):
    if not allow(f"email:{payload.email}", limit=5, window_seconds=3600):
        raise HTTPException(status_code=429, detail="Too many requests")
    u = db.query(User).filter(User.email == payload.email.lower()).first()
    if not u:
        return {"status": "ok"}
    token = secrets.token_urlsafe(32)
    vt = VerificationToken(user_id=u.id, channel=VerifyChannel.email, purpose=VerifyPurpose.verify, code_or_token_hash=_hash(token), expires_at=datetime.now(timezone.utc)+timedelta(hours=24))
    db.add(vt)
    db.commit()
    link = f"{settings.WEASYPRINT_BASE_URL}/auth/verify-email?token={token}"
    send_email_verification.delay(u.email, link)
    return {"status": "ok"}

class VerifyEmailPayload(BaseModel):
    token: str

@router.post("/verify-email")
def verify_email(payload: VerifyEmailPayload, db: Session = Depends(get_db)):
    h = _hash(payload.token)
    vt = db.query(VerificationToken).filter(VerificationToken.code_or_token_hash == h, VerificationToken.used_at == None).first()
    if not vt or vt.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    u = db.query(User).get(vt.user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    u.is_email_verified = True
    vt.used_at = datetime.now(timezone.utc)
    db.add_all([u, vt])
    db.commit()
    return {"status": "ok"}

class PhoneOtpPayload(BaseModel):
    phone: str
    code: str

class SendPhoneOtpPayload(BaseModel):
    phone: str

@router.post("/send-phone-otp")
def send_phone(payload: SendPhoneOtpPayload, db: Session = Depends(get_db)):
    if not allow(f"phone:{payload.phone}", limit=5, window_seconds=3600):
        raise HTTPException(status_code=429, detail="Too many requests")
    u = db.query(User).filter(User.phone == payload.phone).first()
    if not u:
        return {"status": "ok"}
    code = f"{secrets.randbelow(1000000):06d}"
    vt = VerificationToken(user_id=u.id, channel=VerifyChannel.sms, purpose=VerifyPurpose.verify, code_or_token_hash=_hash(code), expires_at=datetime.now(timezone.utc)+timedelta(minutes=10))
    db.add(vt)
    db.commit()
    send_sms_otp.delay(u.phone, code)
    return {"status": "ok"}

class VerifyPhonePayload(BaseModel):
    phone: str
    code: str

@router.post("/verify-phone")
def verify_phone(payload: VerifyPhonePayload, db: Session = Depends(get_db)):
    h = _hash(payload.code)
    u = db.query(User).filter(User.phone == payload.phone).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    vt = db.query(VerificationToken).filter(VerificationToken.user_id == u.id, VerificationToken.channel == VerifyChannel.sms, VerificationToken.purpose == VerifyPurpose.verify, VerificationToken.used_at == None).order_by(VerificationToken.expires_at.desc()).first()
    if not vt or vt.code_or_token_hash != h or vt.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired code")
    u.is_phone_verified = True
    vt.used_at = datetime.now(timezone.utc)
    db.add_all([u, vt])
    db.commit()
    return {"status": "ok"}

class ForgotPayload(BaseModel):
    identifier: str

@router.post("/forgot-password")
def forgot_password(payload: ForgotPayload, db: Session = Depends(get_db)):
    if not allow(f"forgot:{payload.identifier}", limit=5, window_seconds=3600):
        raise HTTPException(status_code=429, detail="Too many requests")
    idf = payload.identifier.lower()
    u = db.query(User).filter((User.email == idf) | (User.phone == idf)).first()
    if not u:
        return {"status": "ok"}
    if u.email == idf:
        token = secrets.token_urlsafe(32)
        vt = VerificationToken(user_id=u.id, channel=VerifyChannel.email, purpose=VerifyPurpose.reset, code_or_token_hash=_hash(token), expires_at=datetime.now(timezone.utc)+timedelta(hours=2))
        db.add(vt); db.commit()
        link = f"{settings.WEASYPRINT_BASE_URL}/auth/reset?token={token}"
        send_email_verification.delay(u.email, link)
    else:
        code = f"{secrets.randbelow(1000000):06d}"
        vt = VerificationToken(user_id=u.id, channel=VerifyChannel.sms, purpose=VerifyPurpose.reset, code_or_token_hash=_hash(code), expires_at=datetime.now(timezone.utc)+timedelta(minutes=10))
        db.add(vt); db.commit()
        send_sms_otp.delay(u.phone, code)
    return {"status": "ok"}

class ResetPayload(BaseModel):
    token: str | None = None
    code: str | None = None
    password: str

@router.post("/reset-password")
def reset_password(payload: ResetPayload, db: Session = Depends(get_db)):
    if not payload.password or len(payload.password) < 8:
        raise HTTPException(status_code=400, detail="Weak password")
    vt: VerificationToken | None = None
    if payload.token:
        h = _hash(payload.token)
        vt = db.query(VerificationToken).filter(VerificationToken.code_or_token_hash == h, VerificationToken.purpose == VerifyPurpose.reset, VerificationToken.used_at == None).first()
    elif payload.code:
        h = _hash(payload.code)
        vt = db.query(VerificationToken).filter(VerificationToken.code_or_token_hash == h, VerificationToken.purpose == VerifyPurpose.reset, VerificationToken.used_at == None).first()
    if not vt or vt.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    u = db.query(User).get(vt.user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    u.password_hash = hash_password(payload.password)
    vt.used_at = datetime.now(timezone.utc)
    db.add_all([u, vt]); db.commit()
    return {"status": "ok"} 