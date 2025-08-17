from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from decimal import Decimal
from app.db import get_db
from app.models import Job

router = APIRouter(prefix="/jobs", tags=["jobs"]) 

class JobCreatePayload(BaseModel):
    origin: dict
    destination: dict
    weight_tonnes: Decimal
    cargo_type: Optional[str] = None

@router.get("")
def list_jobs(status: Optional[str] = Query(None), db: Session = Depends(get_db)):
    # Minimal: return all jobs (status filter ignored in this stub)
    rows = db.query(Job).all()
    return [
        {
            "id": j.id,
            "cargo_type": j.cargo_type,
            "origin": j.origin,
            "destination": j.destination,
            "weight_tonnes": str(j.weight_tonnes),
            "status": j.status.value if j.status else None,
        }
        for j in rows
    ]

@router.post("")
def create_job(payload: JobCreatePayload, db: Session = Depends(get_db)):
    j = Job(
        business_id="stub-business",
        origin=payload.origin,
        destination=payload.destination,
        weight_tonnes=payload.weight_tonnes,
        cargo_type=payload.cargo_type,
    )
    db.add(j)
    db.commit()
    db.refresh(j)
    return {"id": j.id} 