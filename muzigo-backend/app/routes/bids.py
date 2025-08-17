from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import BidCreate
from app.db import get_db
from app.crud.bids import place_or_update_bid

router = APIRouter(prefix="/bids", tags=["bids"])

@router.post("/")
def create_bid(payload: BidCreate, db: Session = Depends(get_db), current_user: str | None = None):
    try:
        bid_id = place_or_update_bid(
            db,
            trucker_id=current_user or "trucker-test-id",
            job_id=payload.job_id,
            vehicle_id=payload.vehicle_id,
            amount=payload.amount,
        )
        return {"status": "ok", "bid_id": bid_id}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
