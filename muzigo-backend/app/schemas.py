from pydantic import BaseModel
from typing import Optional
from decimal import Decimal

class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    role: str
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    password: Optional[str]

class JobCreate(BaseModel):
    origin: dict
    destination: dict
    cargo_type: Optional[str]
    weight_tonnes: Decimal
    volume_m3: Optional[Decimal]
    pickup_window_start: Optional[str]
    pickup_window_end: Optional[str]
    budget_min: Optional[Decimal]
    budget_max: Optional[Decimal]

class BidCreate(BaseModel):
    job_id: str
    vehicle_id: str
    amount: Decimal
    message: Optional[str]
