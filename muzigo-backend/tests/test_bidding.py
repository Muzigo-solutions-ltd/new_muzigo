import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.models import Bid, BidStatus, BidHistory, User, UserRole, Job, Vehicle
from app.crud.bids import place_or_update_bid


@pytest.fixture()
def db_session(tmp_path):
    # Use SQLite for tests
    engine = create_engine("sqlite:///:memory:", future=True)
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        # Seed minimal entities
        u1 = User(id="u1", role=UserRole.trucker)
        u2 = User(id="u2", role=UserRole.business)
        v1 = Vehicle(id="v1", owner_id="u1", plate_number="P1", vehicle_type="truck", capacity_tonnes=Decimal("1"))
        j1 = Job(id="j1", business_id="u2", origin={}, destination={}, weight_tonnes=Decimal("1"))
        session.add_all([u1, u2, v1, j1])
        session.commit()
        yield session
    finally:
        session.close()


def test_first_bid_sets_lowest(db_session):
    bid_id = place_or_update_bid(db_session, trucker_id="u1", job_id="j1", vehicle_id="v1", amount=Decimal("1000.00"))
    b = db_session.get(Bid, bid_id)
    assert b is not None
    assert b.is_lowest is True


def test_descending_rule_enforced(db_session):
    # First bid
    place_or_update_bid(db_session, trucker_id="u1", job_id="j1", vehicle_id="v1", amount=Decimal("1000.00"))
    # Second bid must be less than current min by decrement or percent
    with pytest.raises(ValueError):
        place_or_update_bid(db_session, trucker_id="u1", job_id="j1", vehicle_id="v1", amount=Decimal("999.99")) 