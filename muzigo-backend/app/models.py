import enum
import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, DECIMAL, Enum, JSON, Integer, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db import Base


def gen_uuid():
    return str(uuid.uuid4())


class UserRole(str, enum.Enum):
    business = 'business'
    trucker = 'trucker'
    admin = 'admin'


class UserStatus(str, enum.Enum):
    active = 'active'
    suspended = 'suspended'
    pending = 'pending'


class User(Base):
    __tablename__ = 'users'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    role = Column(Enum(UserRole, name="userrole"), nullable=False)
    name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True, unique=True, index=True)
    phone = Column(String(32), nullable=True, unique=True, index=True)
    password_hash = Column(String(255), nullable=True)
    is_email_verified = Column(Boolean, default=False)
    is_phone_verified = Column(Boolean, default=False)
    status = Column(Enum(UserStatus, name="userstatus"), default=UserStatus.pending)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(String(36), nullable=True)
    updated_by = Column(String(36), nullable=True)


class BusinessVerificationStatus(str, enum.Enum):
    unverified = 'unverified'
    pending_review = 'pending_review'
    verified = 'verified'
    rejected = 'rejected'


class BusinessProfile(Base):
    __tablename__ = 'business_profiles'
    user_id = Column(String(36), ForeignKey('users.id'), primary_key=True)
    business_name = Column(String(255), nullable=False)
    trading_name = Column(String(255), nullable=True)
    tin_vat_number = Column(String(64), nullable=True)
    registration_number = Column(String(128), nullable=True)
    country = Column(String(64), nullable=True)
    region = Column(String(64), nullable=True)
    city = Column(String(64), nullable=True)
    street_address = Column(String(255), nullable=True)
    postal_code = Column(String(32), nullable=True)
    latitude = Column(DECIMAL(10, 6), nullable=True)
    longitude = Column(DECIMAL(10, 6), nullable=True)
    contact_person_name = Column(String(255), nullable=True)
    contact_person_email = Column(String(255), nullable=True)
    contact_person_phone = Column(String(32), nullable=True)
    industry = Column(String(128), nullable=True)
    company_size = Column(String(64), nullable=True)
    documents = Column(JSON, nullable=True)
    verification_status = Column(Enum(BusinessVerificationStatus, name="bizverifystatus"), default=BusinessVerificationStatus.unverified)
    verification_notes = Column(Text, nullable=True)


class TruckerVettingStatus(str, enum.Enum):
    unverified = 'unverified'
    kyc_pending = 'kyc_pending'
    kyc_in_review = 'kyc_in_review'
    kyc_verified = 'kyc_verified'
    rejected = 'rejected'


class TruckerProfile(Base):
    __tablename__ = 'trucker_profiles'
    user_id = Column(String(36), ForeignKey('users.id'), primary_key=True)
    first_name = Column(String(128), nullable=True)
    last_name = Column(String(128), nullable=True)
    dob = Column(String(32), nullable=True)
    gender = Column(String(32), nullable=True)
    national_id_number = Column(String(64), nullable=True)
    passport_number = Column(String(64), nullable=True)
    country_of_residence = Column(String(64), nullable=True)
    address = Column(String(255), nullable=True)
    emergency_contact_name = Column(String(128), nullable=True)
    emergency_contact_phone = Column(String(32), nullable=True)
    driver_license_number = Column(String(64), nullable=True)
    driver_license_class = Column(String(64), nullable=True)
    driver_license_country = Column(String(64), nullable=True)
    driver_license_expiry = Column(String(32), nullable=True)
    profile_photo_url = Column(String(512), nullable=True)
    years_experience = Column(Integer, nullable=True)
    languages = Column(JSON, nullable=True)
    vetting_status = Column(Enum(TruckerVettingStatus, name="truckervettingstatus"), default=TruckerVettingStatus.unverified)
    vetting_notes = Column(Text, nullable=True)


class FaceMatchResult(str, enum.Enum):
    match = 'match'
    no_match = 'no_match'
    inconclusive = 'inconclusive'


class TruckerKycStatus(str, enum.Enum):
    submitted = 'submitted'
    auto_pass = 'auto_pass'
    auto_flag = 'auto_flag'
    needs_manual_review = 'needs_manual_review'
    approved = 'approved'
    rejected = 'rejected'


class TruckerKyc(Base):
    __tablename__ = 'trucker_kyc'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey('users.id'), index=True)
    id_type = Column(Enum('national_id', 'passport', name='kyc_id_type'), nullable=False)
    id_number = Column(String(64), nullable=False)
    id_country = Column(String(64), nullable=True)
    id_expiry = Column(String(32), nullable=True)
    id_front_url = Column(String(512), nullable=True)
    id_back_url = Column(String(512), nullable=True)
    selfie_url = Column(String(512), nullable=True)
    liveness_video_url = Column(String(512), nullable=True)
    face_match_score = Column(DECIMAL(5, 4), nullable=True)
    face_match_result = Column(Enum(FaceMatchResult, name='facematchresult'), nullable=True)
    ocr_payload = Column(JSON, nullable=True)
    checks = Column(JSON, nullable=True)
    status = Column(Enum(TruckerKycStatus, name='truckerkcystatus'), default=TruckerKycStatus.submitted)
    reviewer_id = Column(String(36), ForeignKey('users.id'), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class VerifyPurpose(str, enum.Enum):
    verify = 'verify'
    reset = 'reset'


class VerifyChannel(str, enum.Enum):
    sms = 'sms'
    email = 'email'


class VerificationToken(Base):
    __tablename__ = 'verification_tokens'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey('users.id'), index=True)
    channel = Column(Enum(VerifyChannel, name='verifychannel'), nullable=False)
    purpose = Column(Enum(VerifyPurpose, name='verifypurpose'), nullable=False)
    code_or_token_hash = Column(String(255), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    attempts_count = Column(Integer, default=0)
    sent_via = Column(String(64), nullable=True)
    meta = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class RefreshSession(Base):
    __tablename__ = 'refresh_sessions'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    user_id = Column(String(36), ForeignKey('users.id'), index=True)
    refresh_token_hash = Column(String(255), nullable=False)
    user_agent = Column(String(255), nullable=True)
    ip = Column(String(64), nullable=True)
    device_label = Column(String(128), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    replaced_by = Column(String(36), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ReviewType(str, enum.Enum):
    kyc = 'kyc'
    document = 'document'


class ReviewStatus(str, enum.Enum):
    open = 'open'
    in_progress = 'in_progress'
    closed = 'closed'


class AdminReviewQueue(Base):
    __tablename__ = 'admin_review_queue'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    subject_user_id = Column(String(36), ForeignKey('users.id'))
    type = Column(Enum(ReviewType, name='reviewtype'))
    status = Column(Enum(ReviewStatus, name='reviewstatus'), default=ReviewStatus.open)
    priority = Column(Integer, default=0)
    payload = Column(JSON, nullable=True)
    assignee_admin_id = Column(String(36), ForeignKey('users.id'), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# Existing logistics domain models (kept)
class Vehicle(Base):
    __tablename__ = 'vehicles'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    owner_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    plate_number = Column(String(50), nullable=False)
    vehicle_type = Column(String(50), nullable=False)
    capacity_tonnes = Column(DECIMAL(8, 2), nullable=False)
    dimensions = Column(JSON, nullable=True)
    documents = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    owner = relationship('User')


class JobStatus(str, enum.Enum):
    draft = 'draft'
    open_for_bids = 'open_for_bids'
    broadcasted = 'broadcasted'
    assigned = 'assigned'
    in_transit = 'in_transit'
    delivered = 'delivered'
    cancelled = 'cancelled'


class Job(Base):
    __tablename__ = 'jobs'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    business_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    origin = Column(JSON, nullable=False)
    destination = Column(JSON, nullable=False)
    cargo_type = Column(String(255), nullable=True)
    weight_tonnes = Column(DECIMAL(8, 2), nullable=False)
    volume_m3 = Column(DECIMAL(10, 2), nullable=True)
    pickup_window_start = Column(DateTime(timezone=True), nullable=True)
    pickup_window_end = Column(DateTime(timezone=True), nullable=True)
    status = Column(Enum(JobStatus, name="jobstatus"), default=JobStatus.open_for_bids)
    budget_min = Column(DECIMAL(12, 2), nullable=True)
    budget_max = Column(DECIMAL(12, 2), nullable=True)
    attachments = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BidStatus(str, enum.Enum):
    placed = 'placed'
    withdrawn = 'withdrawn'
    accepted = 'accepted'
    rejected = 'rejected'


class Bid(Base):
    __tablename__ = 'bids'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    job_id = Column(String(36), ForeignKey('jobs.id'), nullable=False, index=True)
    trucker_id = Column(String(36), ForeignKey('users.id'), nullable=False)
    vehicle_id = Column(String(36), ForeignKey('vehicles.id'), nullable=False)
    amount = Column(DECIMAL(12, 2), nullable=False)
    status = Column(Enum(BidStatus, name="bidstatus"), default=BidStatus.placed)
    is_lowest = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=True)


class BidHistory(Base):
    __tablename__ = 'bid_history'
    id = Column(String(36), primary_key=True, default=gen_uuid)
    bid_id = Column(String(36), nullable=True)
    job_id = Column(String(36), nullable=False)
    trucker_id = Column(String(36), nullable=False)
    old_amount = Column(DECIMAL(12, 2), nullable=True)
    new_amount = Column(DECIMAL(12, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
