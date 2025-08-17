from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models import Bid, BidStatus, BidHistory
from app.config import settings


def place_or_update_bid(db: Session, trucker_id: str, job_id: str, vehicle_id: str, amount: Decimal) -> str:
    with db.begin():
        current_min_row = db.execute(
            select(func.min(Bid.amount)).where(Bid.job_id == job_id, Bid.status == BidStatus.placed).with_for_update()
        )
        res = current_min_row.scalar()
        current_min = Decimal(res) if res is not None else None

        min_decrement = Decimal(str(settings.MIN_BID_DECREMENT))
        min_percent = Decimal(str(settings.MIN_BID_PERCENT))
        min_allowed_bid = Decimal(str(settings.MIN_ALLOWED_BID)) if hasattr(settings, "MIN_ALLOWED_BID") else None

        existing_bid = db.execute(
            select(Bid).where(Bid.job_id == job_id, Bid.trucker_id == trucker_id)
        ).scalar_one_or_none()

        # Determine baseline: compare against lowest excluding self when applicable,
        # otherwise compare against the bidder's own existing amount if present,
        # else no baseline (first bid)
        baseline: Decimal | None = None
        if current_min is not None:
            if existing_bid and existing_bid.amount == current_min:
                r2 = db.execute(
                    select(func.min(Bid.amount)).where(
                        Bid.job_id == job_id,
                        Bid.status == BidStatus.placed,
                        Bid.trucker_id != trucker_id,
                    )
                ).scalar()
                baseline = Decimal(r2) if r2 is not None else existing_bid.amount
            else:
                baseline = current_min
        elif existing_bid is not None:
            baseline = existing_bid.amount

        # Enforce minimum allowed bid floor (if configured)
        if min_allowed_bid is not None and amount < min_allowed_bid:
            raise ValueError(f"Bid amount cannot be lower than minimum allowed bid {min_allowed_bid}.")

        # Validation relative to baseline
        if baseline is not None:
            fixed_floor = baseline - min_decrement
            percent_floor = (baseline * (Decimal(1) - min_percent)).quantize(Decimal('0.01'))
            if amount >= baseline:
                raise ValueError(f"Your bid must be lower than the current lowest bid: {baseline}")
            # Must satisfy at least one of the floors
            if not (amount <= fixed_floor or amount <= percent_floor):
                raise ValueError(
                    f"Bid decrement must be at least {min_decrement} or {min_percent * 100}% of current bid."
                )

        if existing_bid:
            old_amount = existing_bid.amount
            existing_bid.amount = amount
            existing_bid.vehicle_id = vehicle_id
            existing_bid.status = BidStatus.placed
            db.add(existing_bid)
            db.flush()
            bid_id = existing_bid.id
            db.add(
                BidHistory(
                    bid_id=bid_id,
                    job_id=job_id,
                    trucker_id=trucker_id,
                    old_amount=old_amount,
                    new_amount=amount,
                )
            )
        else:
            bid = Bid(job_id=job_id, trucker_id=trucker_id, vehicle_id=vehicle_id, amount=amount, status=BidStatus.placed)
            db.add(bid)
            db.flush()
            bid_id = bid.id
            db.add(
                BidHistory(
                    bid_id=bid_id,
                    job_id=job_id,
                    trucker_id=trucker_id,
                    old_amount=None,
                    new_amount=amount,
                )
            )

        rows = db.execute(
            select(Bid).where(Bid.job_id == job_id, Bid.status == BidStatus.placed).order_by(Bid.amount.asc())
        ).scalars().all()
        lowest_id = rows[0].id if rows else None
        for r in rows:
            r.is_lowest = (r.id == lowest_id)
            db.add(r)

    return bid_id
