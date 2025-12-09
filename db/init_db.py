# db/init_db.py
from db.base import Base, engine
from governance.models import ReferralRecord, GovernanceEvent  # noqa: F401


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
